"""Event registration API surface: checkout, event detail, my registrations, cancel.

Friendly to both HTMX fragments and a thin Astro client: every endpoint returns a
stable JSON shape and never leaks payment secrets.
"""

from __future__ import annotations

import csv
import json
import logging
from decimal import Decimal, InvalidOperation

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q, Sum
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from apps.pages.events.models import SEAT_HOLDING_STATUSES, EventRegistration, TicketType
from apps.pages.events.services import (
    EventLifecycleError,
    RefundError,
    RegistrationError,
    increment_checkout_start,
    increment_event_view,
    record_registration,
    refund_registration,
)
from apps.pages.events.services.registrations import (
    active_registration_for,
    register,
)
from apps.pages.events.services.registrations import (
    cancel as cancel_registration,
)
from apps.payments.gateways import (
    MockGateway,
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
    get_gateway,
)
from apps.payments.services import mark_completed, start_transaction

User = get_user_model()
logger = logging.getLogger(__name__)

# Safari 11-era clients can send a navigation as AJAX and Django sees it as a CSRF
# mismatch on the profile fragment endpoint; re-issue a clean 403 with the expected
# shape instead of a bare CSRF page.
_HTTP_METHOD_NOT_ALLOWED = JsonResponse(
    {"status": "error", "code": "method_not_allowed"}, status=405
)


def _auth_error(request: HttpRequest) -> JsonResponse | None:
    """Return the 401 payload for an anonymous caller, else ``None``."""
    if request.user.is_authenticated:
        return None
    return JsonResponse(
        {
            "status": "error",
            "code": "auth_required",
            "message": "Sign in to continue.",
            "login_url": f"/accounts/login/?next={request.path}",
        },
        status=401,
    )


def _json_payload(request: HttpRequest) -> dict:
    """Read a JSON body (Astro client) or the form body (HTMX fallback)."""
    if "json" in (request.content_type or ""):
        try:
            data = json.loads(request.body or b"{}")
        except (TypeError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}
    return {key: value for key, value in request.POST.items()}


def _not_found(msg="Not found."):
    return JsonResponse({"status": "error", "code": "not_found", "message": msg}, status=404)


def _bad_request(code, message, extra=None):
    payload = {"status": "error", "code": code, "message": message}
    if extra:
        payload["details"] = extra
    return JsonResponse(payload, status=400)


def _server_unavailable(code, message):
    return JsonResponse({"status": "error", "code": code, "message": message}, status=503)


def event_detail_view(request: HttpRequest, slug: str):
    """Public read-only view of one event, enriched with the caller's status.

    Used by the Astro frontend for the event detail page and by the profile
    fragment when it renders a small inline event card.
    """
    from apps.handlers.models.manage.event import Event

    event = Event.objects.filter(slug=slug, status='published').first()
    if event is None:
        return _not_found("Event not found.")

    increment_event_view(event)

    current_price = Decimal(str(event.current_price or 0))
    tickets = list(
        TicketType.objects.filter(event=event)
        .only("id", "name", "price", "currency", "capacity", "is_active")
        .order_by("sort_order", "price", "name")
    )

    seats_remaining = None
    if event.capped:
        sold = (
            EventRegistration.objects.filter(event=event, status__in=SEAT_HOLDING_STATUSES)
            .aggregate(total=Sum("quantity"))["total"]
            or 0
        )
        seats_remaining = max(0, int((event.capacity or 0) - sold))

    user = request.user if request.user.is_authenticated else None
    my_registration = None
    if user and user.is_authenticated:
        reg = active_registration_for(user, event)
        if reg:
            my_registration = {
                "id": reg.pk,
                "status": reg.status,
                "quantity": reg.quantity,
                "total": str(reg.total),
                "tickets_purchased": int(reg.quantity),
            }

    priced_tickets = [
        {
            "id": int(t.pk),
            "name": t.name,
            "price": str(t.price),
            "currency": t.currency,
            "seats_remaining": t.seats_remaining,
        }
        for t in tickets
        if t.is_active
    ]

    return JsonResponse(
        {
            "id": event.pk,
            "slug": event.slug,
            "title": event.title,
            "short_description": event.short_description,
            "description": event.description,
            "start_date": event.start_date.isoformat() if event.start_date else None,
            "end_date": event.end_date.isoformat() if event.end_date else None,
            "timezone": event.timezone or "UTC",
            "location": event.location,
            "is_online": event.is_online,
            "is_free": current_price <= 0,
            "tickets": priced_tickets,
            "min_quantity": int(event.min_quantity or 1),
            "seats_remaining": seats_remaining,
            "authenticated": bool(user and user.is_authenticated),
            "my_registration": my_registration,
        }
    )


# ── Public index: search, filters, past archive ───────────────────────
LIST_PER_PAGE = 12
MAX_PER_PAGE = 50

# Staff, administrators and employees may publish events; every other profile
# type is read-only. Kept next to the API so the profile panel and the HTMX
# ``EventCreateFragment`` can agree on one rule.
ORGANIZER_PROFILE_TYPES = {"ADM", "EMP"}


def _event_summary(event) -> dict:
    """One card-sized row for the event index.

    Deliberately smaller than :func:`event_detail_view`: an index row carries
    no ticket tiers and no per-visitor registration state.
    """
    tickets = [t for t in event.ticket_types.all() if t.is_active]
    paid = [t for t in tickets if not t.is_free]
    lowest = min((t.price for t in paid), default=None)

    seats_left = None
    if event.capped:
        sold = (
            EventRegistration.objects.filter(event=event, status__in=SEAT_HOLDING_STATUSES)
            .aggregate(total=Sum("quantity"))["total"]
            or 0
        )
        seats_left = max(0, int((event.capacity or 0) - sold))

    return {
        "slug": event.slug,
        "title": event.title,
        "short_description": event.short_description,
        "event_type": event.event_type,
        "event_type_label": event.event_type_label,
        "location_mode": event.location_mode,
        "location": event.location,
        "start_date": event.start_date.isoformat() if event.start_date else None,
        "end_date": event.end_date.isoformat() if event.end_date else None,
        "timezone": event.timezone,
        "is_online": event.is_online,
        "is_free": event.is_free or lowest is None or lowest <= 0,
        "price": str(lowest) if lowest is not None else None,
        "currency": paid[0].currency if paid else getattr(settings, "PAYMENTS_CURRENCY", "USD"),
        "seats_remaining": seats_left,
    }


def _query_int(request: HttpRequest, key: str, default: int) -> int:
    try:
        return int(request.GET.get(key, default))
    except (TypeError, ValueError):
        return default


@require_GET
def events_list_view(request: HttpRequest):
    """Public event index: free-text search, type/mode filters, past archive.

    Query parameters (all optional): ``q``, ``type``, ``mode``
    (``online``/``in_person``/``hybrid``), ``when``
    (``upcoming``/``past``/``all``), ``page`` and ``per_page``.
    """
    from apps.handlers.models.manage.event import Event

    qs = Event.objects.filter(status='published')

    query = (request.GET.get("q") or "").strip()
    if query:
        qs = qs.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(location__icontains=query)
        )

    event_type = (request.GET.get("type") or "").strip()
    if event_type not in Event.EventType.values:
        event_type = ""
    else:
        qs = qs.filter(event_type=event_type)

    now = timezone.now()
    when = (request.GET.get("when") or "upcoming").strip().lower()
    if when == "past":
        qs = qs.filter(start_date__lt=now).order_by("-start_date")
    elif when == "all":
        qs = qs.order_by("-start_date")
    else:
        when = "upcoming"
        # Undated events have not happened yet, so they stay upcoming.
        qs = qs.filter(Q(start_date__gte=now) | Q(start_date__isnull=True)).order_by(
            "start_date"
        )

    location_mode = (request.GET.get("mode") or "").strip()
    rows = list(qs)
    if location_mode in Event.LocationMode.values:
        # ``location_mode`` is derived from type + flags, not a stored column.
        rows = [event for event in rows if event.location_mode == location_mode]
    else:
        location_mode = ""

    per_page = min(max(_query_int(request, "per_page", LIST_PER_PAGE), 1), MAX_PER_PAGE)
    page = max(_query_int(request, "page", 1), 1)
    count = len(rows)
    pages = max((count + per_page - 1) // per_page, 1)
    offset = (page - 1) * per_page

    return JsonResponse(
        {
            "results": [_event_summary(event) for event in rows[offset : offset + per_page]],
            "count": count,
            "page": page,
            "pages": pages,
            "per_page": per_page,
            "filters": {
                "q": query,
                "type": event_type,
                "mode": location_mode,
                "when": when,
            },
            "facets": {
                "types": [
                    {"value": value, "label": label}
                    for value, label in Event.EventType.choices
                ],
                "modes": [
                    {"value": value, "label": label}
                    for value, label in Event.LocationMode.choices
                ],
            },
        }
    )


def organizer_profile_type(user) -> str:
    """The account's ``Person.profile_type``, or ``''`` without a profile.

    Accounts created before the profile signal, or by tooling that skips it,
    have no ``Person`` at all — a reverse one-to-one raises there rather than
    returning ``None``, so the lookup is guarded.
    """
    try:
        profile = user.profile
    except (AttributeError, ObjectDoesNotExist):
        return ""
    return str(getattr(profile, "profile_type", "") or "")


def user_can_organize(user) -> bool:
    """Staff, administrators and employees may publish events."""
    if user is None or not getattr(user, "is_authenticated", False):
        return False
    if user.is_staff or user.is_superuser:
        return True
    return organizer_profile_type(user) in ORGANIZER_PROFILE_TYPES


@require_http_methods(["GET", "POST"])
def organizer_events_view(request: HttpRequest):
    """GET the events this account organized; POST a new draft event.

    ``GET`` answers ``can_organize`` for every signed-in account so the profile
    panel can explain the rule; ``POST`` is strictly gated and returns
    ``403 not_organizer`` for anyone outside the organizer profile types.
    """
    from apps.handlers.models.manage.event import Event

    auth = _auth_error(request)
    if auth is not None:
        return auth

    if request.method == "GET":
        can_organize = user_can_organize(request.user)
        organized = (
            [_event_summary(event) for event in Event.objects.filter(organizer=request.user).order_by("-start_date")]
            if can_organize
            else []
        )
        return JsonResponse(
            {
                "can_organize": can_organize,
                "profile_type": organizer_profile_type(request.user),
                "events": organized,
            }
        )

    if not user_can_organize(request.user):
        return JsonResponse(
            {
                "status": "error",
                "code": "not_organizer",
                "message": "Your account cannot publish events.",
            },
            status=403,
        )

    payload = _json_payload(request)
    title = str(payload.get("title") or "").strip()
    if not title:
        return _bad_request("title_required", "A title is required.")

    event_type = str(payload.get("event_type") or "").strip()
    if event_type not in Event.EventType.values:
        event_type = Event.EventType.OTHER

    start_date = _parse_payload_datetime(payload.get("start_date"))
    if start_date is _INVALID_DATETIME:
        return _bad_request("invalid_date", "The start date is invalid.")
    end_date = _parse_payload_datetime(payload.get("end_date"))
    if end_date is _INVALID_DATETIME:
        return _bad_request("invalid_date", "The end date is invalid.")

    capacity = None
    raw_capacity = payload.get("capacity")
    if raw_capacity not in (None, ""):
        try:
            capacity = int(raw_capacity)
        except (TypeError, ValueError):
            return _bad_request("invalid_capacity", "Capacity must be a whole number.")
        if capacity < 1:
            capacity = None

    event = Event.objects.create(
        title=title[:200],
        description=str(payload.get("description") or "")[:5000],
        event_type=event_type,
        start_date=start_date,
        end_date=end_date,
        location=str(payload.get("location") or "")[:250],
        is_free=bool(payload.get("is_free")),
        capacity=capacity,
        timezone=str(payload.get("timezone") or "")[:64],
        online_join_url=str(payload.get("online_join_url") or "")[:200],
        organizer=request.user,
        status="draft",
    )
    logger.info("Event %s created by %s", event.pk, request.user.pk)
    return JsonResponse({"event": _event_summary(event), "can_organize": True}, status=201)


@require_http_methods(["GET", "PATCH", "DELETE", "POST"])
def organizer_event_action_view(request: HttpRequest, slug: str):
    """Organizer lifecycle actions on their own event.

    GET    → event detail (organizer-owned, any status)
    PATCH  → update draft/pending event fields
    DELETE → delete a draft event
    POST   → submit / cancel / duplicate (action in body ``{"action": "..."}``)
    """
    from apps.handlers.models.manage.event import Event
    from apps.pages.events.services import (
        approve_event as svc_approve,
    )
    from apps.pages.events.services import (
        cancel_event as svc_cancel,
    )
    from apps.pages.events.services import (
        duplicate_event as svc_duplicate,
    )
    from apps.pages.events.services import (
        publish_event as svc_publish,
    )
    from apps.pages.events.services import (
        reject_event as svc_reject,
    )
    from apps.pages.events.services import (
        submit_for_review as svc_submit,
    )
    from apps.pages.events.services import (
        unpublish_event as svc_unpublish,
    )

    auth = _auth_error(request)
    if auth is not None:
        return auth

    try:
        event = Event.objects.get(slug=slug, organizer=request.user)
    except Event.DoesNotExist:
        return _not_found("Event not found or not owned by you.")

    if request.method == "GET":
        detail = _event_summary(event)
        # Editable fields the organizer panel needs but the public index row
        # deliberately omits.
        detail.update(
            {
                "description": event.description,
                "capacity": event.capacity,
                "timezone": event.timezone,
                "online_join_url": event.online_join_url,
            }
        )
        return JsonResponse({"event": detail, "status": event.status})

    if request.method == "DELETE":
        if event.status != "draft":
            return _bad_request(
                "not_draft", "Only draft events can be deleted by the organizer."
            )
        event.delete()
        return JsonResponse({"status": "deleted"})

    if request.method == "PATCH":
        if event.status not in ("draft", "pending_review"):
            return _bad_request(
                "not_editable",
                "Only draft or pending_review events can be edited by the organizer.",
            )
        payload = _json_payload(request)
        for field in (
            "title",
            "description",
            "event_type",
            "start_date",
            "end_date",
            "location",
            "is_free",
            "capacity",
            "timezone",
            "online_join_url",
        ):
            if field in payload:
                value = payload[field]
                if field == "start_date" or field == "end_date":
                    parsed = _parse_payload_datetime(value)
                    if parsed is _INVALID_DATETIME:
                        return _bad_request("invalid_date", f"{field} is invalid.")
                    value = parsed
                elif field == "capacity" and value not in (None, ""):
                    try:
                        value = int(value)
                    except (TypeError, ValueError):
                        return _bad_request("invalid_capacity", "Capacity must be a whole number.")
                setattr(event, field, value)
        event.save()
        return JsonResponse({"event": _event_summary(event), "status": event.status})

    if request.method == "POST":
        payload = _json_payload(request)
        action = str(payload.get("action") or "").strip()

        if action == "submit":
            try:
                svc_submit(event, actor=request.user)
            except EventLifecycleError as exc:
                return _bad_request("lifecycle_error", exc.message)
            return JsonResponse({"event": _event_summary(event), "status": event.status})

        if action == "cancel":
            refund_paid = bool(payload.get("refund_paid", True))
            try:
                svc_cancel(event, actor=request.user, refund_paid=refund_paid)
            except EventLifecycleError as exc:
                return _bad_request("lifecycle_error", exc.message)
            return JsonResponse({"event": _event_summary(event), "status": event.status})

        if action == "duplicate":
            new_event = svc_duplicate(event, actor=request.user)
            return JsonResponse(
                {"event": _event_summary(new_event), "status": new_event.status},
                status=201,
            )

        return _bad_request("invalid_action", "Unknown action.")

    return _HTTP_METHOD_NOT_ALLOWED


# ── Organizer: ticket tiers, registrations, attendee export ────────────


def _serialize_ticket(ticket: TicketType) -> dict:
    """One ticket tier as the organizer editor consumes it."""
    return {
        "id": ticket.pk,
        "name": ticket.name,
        "description": ticket.description,
        "price": str(ticket.price),
        "currency": ticket.currency,
        "capacity": ticket.capacity,
        "seats_taken": ticket.seats_taken,
        "seats_remaining": ticket.seats_remaining,
        "sales_start": ticket.sales_start.isoformat() if ticket.sales_start else None,
        "sales_end": ticket.sales_end.isoformat() if ticket.sales_end else None,
        "is_active": ticket.is_active,
        "sort_order": ticket.sort_order,
    }


def _organizer_owned_event(request: HttpRequest, slug: str):
    """Resolve an event the caller may manage: staff, or its organizer."""
    from apps.handlers.models.manage.event import Event

    try:
        event = Event.objects.get(slug=slug)
    except Event.DoesNotExist:
        return None, _not_found("Event not found.")

    is_staff = request.user.is_staff or request.user.is_superuser
    if not (is_staff or event.organizer_id == request.user.pk):
        return None, JsonResponse(
            {
                "status": "error",
                "code": "forbidden",
                "message": "You cannot manage this event.",
            },
            status=403,
        )
    return event, None


def _can_edit_tickets(event, user) -> bool:
    """Organizers edit tiers while draft/pending; staff may edit any event."""
    if user.is_staff or user.is_superuser:
        return True
    return event.organizer_id == user.pk and event.status in (
        "draft",
        "pending_review",
    )


def _apply_ticket_payload(ticket: TicketType, payload: dict):
    """Apply validated ticket fields; returns an error response or ``None``."""
    if "name" in payload:
        name = str(payload.get("name") or "").strip()
        if not name:
            return _bad_request("name_required", "A ticket name is required.")
        ticket.name = name[:100]

    if "description" in payload:
        ticket.description = str(payload.get("description") or "")[:2000]

    if "price" in payload:
        try:
            price = Decimal(str(payload.get("price")))
        except (InvalidOperation, TypeError, ValueError):
            return _bad_request("invalid_price", "Price must be a number.")
        if price < 0:
            return _bad_request("invalid_price", "Price cannot be negative.")
        ticket.price = price

    if "currency" in payload:
        ticket.currency = (str(payload.get("currency") or "USD").strip() or "USD")[:3].upper()

    if "capacity" in payload:
        raw = payload.get("capacity")
        if raw in (None, ""):
            ticket.capacity = None
        else:
            try:
                capacity = int(raw)
            except (TypeError, ValueError):
                return _bad_request("invalid_capacity", "Capacity must be a whole number.")
            ticket.capacity = capacity if capacity > 0 else None

    if "is_active" in payload:
        ticket.is_active = bool(payload.get("is_active"))

    if "sort_order" in payload:
        try:
            ticket.sort_order = max(int(payload.get("sort_order") or 0), 0)
        except (TypeError, ValueError):
            return _bad_request("invalid_sort_order", "Sort order must be a whole number.")

    for field in ("sales_start", "sales_end"):
        if field in payload:
            parsed = _parse_payload_datetime(payload.get(field))
            if parsed is _INVALID_DATETIME:
                return _bad_request("invalid_date", f"{field} is invalid.")
            setattr(ticket, field, parsed)

    return None


@require_http_methods(["GET", "POST"])
def organizer_tickets_view(request: HttpRequest, slug: str):
    """GET/POST the ticket tiers for an organizer-owned event."""
    auth = _auth_error(request)
    if auth is not None:
        return auth

    event, error = _organizer_owned_event(request, slug)
    if error is not None:
        return error

    if request.method == "GET":
        return JsonResponse(
            {
                "tickets": [
                    _serialize_ticket(ticket)
                    for ticket in event.ticket_types.all()
                ],
                "can_edit": _can_edit_tickets(event, request.user),
                "event": {
                    "slug": event.slug,
                    "title": event.title,
                    "status": event.status,
                },
            }
        )

    if not _can_edit_tickets(event, request.user):
        return JsonResponse(
            {
                "status": "error",
                "code": "ticket_locked",
                "message": "Only staff can change tickets on a published event.",
            },
            status=403,
        )

    payload = _json_payload(request)
    ticket = TicketType(event=event, name="")
    error = _apply_ticket_payload(ticket, payload)
    if error is not None:
        return error
    if not ticket.name:
        return _bad_request("name_required", "A ticket name is required.")
    ticket.save()
    return JsonResponse({"ticket": _serialize_ticket(ticket)}, status=201)


@require_http_methods(["PATCH", "DELETE"])
def organizer_ticket_detail_view(request: HttpRequest, slug: str, pk: int):
    """PATCH or DELETE one ticket tier on an organizer-owned event."""
    auth = _auth_error(request)
    if auth is not None:
        return auth

    event, error = _organizer_owned_event(request, slug)
    if error is not None:
        return error

    ticket = event.ticket_types.filter(pk=pk).first()
    if ticket is None:
        return _not_found("Ticket not found for this event.")

    if not _can_edit_tickets(event, request.user):
        return JsonResponse(
            {
                "status": "error",
                "code": "ticket_locked",
                "message": "Only staff can change tickets on a published event.",
            },
            status=403,
        )

    if request.method == "DELETE":
        ticket.delete()
        return JsonResponse({"status": "deleted"})

    error = _apply_ticket_payload(ticket, _json_payload(request))
    if error is not None:
        return error
    ticket.save()
    return JsonResponse({"ticket": _serialize_ticket(ticket)})


@require_GET
def organizer_registrations_view(request: HttpRequest, slug: str):
    """The registrations (and attendees) for an organizer-owned event."""
    auth = _auth_error(request)
    if auth is not None:
        return auth

    event, error = _organizer_owned_event(request, slug)
    if error is not None:
        return error

    status = (request.GET.get("status") or "").strip()
    rows = event.registrations.select_related("user", "ticket").prefetch_related(
        "attendees"
    )
    if status:
        rows = rows.filter(status=status)

    return JsonResponse(
        {
            "event": {
                "slug": event.slug,
                "title": event.title,
                "status": event.status,
            },
            "registrations": [
                {
                    "id": registration.pk,
                    "status": registration.status,
                    "quantity": registration.quantity,
                    "total": str(registration.total),
                    "currency": registration.currency,
                    "contact_email": registration.contact_email,
                    "ticket": registration.ticket.name if registration.ticket else None,
                    "user": {
                        "id": registration.user_id,
                        "username": registration.user.get_username(),
                        "email": registration.user.email,
                    },
                    "created_at": registration.created_at.isoformat(),
                    "hold_expires_at": (
                        registration.hold_expires_at.isoformat()
                        if registration.hold_expires_at
                        else None
                    ),
                    "attendees": [
                        {
                            "name": str(attendee).strip(),
                            "email": attendee.email,
                            "role": attendee.role,
                            "checked_in_at": (
                                attendee.checked_in_at.isoformat()
                                if attendee.checked_in_at
                                else None
                            ),
                        }
                        for attendee in registration.attendees.all()
                    ],
                }
                for registration in rows
            ],
        }
    )


@require_POST
def organizer_registration_refund_view(request: HttpRequest, slug: str, pk: int):
    """Refund (or cancel) any registration on an organizer-owned event.

    Staff may act on any event; an organizer only on their own. The policy
    itself lives in :func:`refund_registration`, so the participant endpoint
    and this one cannot drift apart.
    """
    auth = _auth_error(request)
    if auth is not None:
        return auth

    event, error = _organizer_owned_event(request, slug)
    if error is not None:
        return error

    registration = event.registrations.filter(pk=pk).first()
    if registration is None:
        return _not_found("Registration not found for this event.")

    reason = str(_json_payload(request).get("reason") or "").strip()
    try:
        result = refund_registration(
            registration,
            reason=reason or "Refunded by the organizer.",
        )
    except RefundError as exc:
        status = (
            409
            if exc.code == "refund_window_closed"
            else 422
            if exc.code == "refund_unsupported"
            else 502
        )
        return JsonResponse(
            {"status": "error", "code": exc.code, "message": exc.message},
            status=status,
        )

    registration = result.registration
    return JsonResponse(
        {
            "status": "ok",
            "registration": {
                "id": registration.pk,
                "status": registration.status,
                "quantity": registration.quantity,
                "total": str(registration.total),
                "currency": registration.currency,
                "contact_email": registration.contact_email,
            },
            "refund": (
                {
                    "provider": result.provider,
                    "refund_id": result.refund_id,
                    "amount": str(result.amount),
                }
                if result.refund_id
                else None
            ),
        }
    )


@require_GET
def organizer_registrations_export_view(request: HttpRequest, slug: str):
    """CSV attendee sheet for the door (one row per attendee)."""
    auth = _auth_error(request)
    if auth is not None:
        return auth

    event, error = _organizer_owned_event(request, slug)
    if error is not None:
        return error

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = (
        f'attachment; filename="event-{event.slug}-registrations.csv"'
    )
    writer = csv.writer(response)
    writer.writerow(
        [
            "registration_id",
            "status",
            "ticket",
            "quantity",
            "total",
            "currency",
            "contact_email",
            "first_name",
            "last_name",
            "attendee_email",
            "role",
            "checked_in_at",
        ]
    )
    rows = event.registrations.select_related("ticket").prefetch_related("attendees")
    for registration in rows:
        attendees = list(registration.attendees.all())
        if not attendees:
            attendees = [None]
        for attendee in attendees:
            writer.writerow(
                [
                    registration.pk,
                    registration.status,
                    registration.ticket.name if registration.ticket else "",
                    registration.quantity,
                    registration.total,
                    registration.currency,
                    registration.contact_email,
                    getattr(attendee, "first_name", ""),
                    getattr(attendee, "last_name", ""),
                    getattr(attendee, "email", ""),
                    getattr(attendee, "role", ""),
                    (
                        attendee.checked_in_at.isoformat()
                        if attendee is not None and attendee.checked_in_at
                        else ""
                    ),
                ]
            )
    return response


_INVALID_DATETIME = object()


def _parse_payload_datetime(raw) -> object | None:
    """Parse an ISO datetime from a JSON body; ``_INVALID_DATETIME`` when bad."""
    value = str(raw or "").strip()
    if not value:
        return None
    parsed = parse_datetime(value)
    if parsed is None:
        return _INVALID_DATETIME
    return timezone.make_aware(parsed) if timezone.is_naive(parsed) else parsed


class _ProviderUnconfigured(Exception):
    """Payment provider secret key is not configured."""
    pass


class _UnknownProvider(Exception):
    """The requested provider is not supported."""
    pass


def _configure_checkout_route(registration_pk: int, provider: str) -> dict | None:
    """Build a checkout intent for the registration + provider (used by the view and tests)."""
    reg = EventRegistration.objects.select_related("event", "ticket").get(pk=registration_pk)
    return _build_checkout_intent(reg, provider)


def configure_checkout_route(registration_pk: int, provider: str) -> dict | None:
    """Public alias used by tests."""
    return _configure_checkout_route(registration_pk, provider)


@require_POST
def event_checkout_view(request: HttpRequest, slug: str):
    """Convert a ticket/quantity selection into a confirmed or pending registration.

    The caller sends ``{"ticket_id": <id>, "quantity": <n>, "provider": <str>}``.
    Amounts are always recomputed server-side from the canonical ticket.
    """
    auth = _auth_error(request)
    if auth is not None:
        return auth

    from apps.handlers.models.manage.event import Event

    event = Event.objects.filter(slug=slug, status='published').first()
    if event is None:
        return _not_found("Event not found.")

    increment_checkout_start(event)

    payload = _json_payload(request)
    try:
        quantity = int(payload.get("quantity") or 1)
    except (TypeError, ValueError):
        return _bad_request("invalid_quantity", "Quantity must be a whole number.")

    provider = str(payload.get("provider") or "").strip().lower()
    ticket_id = payload.get("ticket_id") or None
    tickets_on_sale = TicketType.objects.filter(event=event, is_active=True)
    has_tickets = tickets_on_sale.exists()

    if ticket_id:
        ticket = tickets_on_sale.filter(pk=ticket_id).first()
        if ticket is None:
            return _not_found("Ticket type not found for this event.")
    elif has_tickets and not event.is_free:
        return _bad_request("ticket_required", "Select a ticket type to continue.")
    else:
        # A free event with no ticket tiers needs no ticket row at all.
        ticket = tickets_on_sale.first() if event.is_free else None

    try:
        reg = register(user=request.user, event=event, ticket=ticket, quantity=quantity)
    except RegistrationError as exc:
        return _bad_request(exc.code, exc.message)

    record_registration(event, reg.total)

    # A waitlisted or already-free registration takes no money at all.
    payment = None
    if reg.status != "waitlisted" and reg.total > 0:
        if not provider:
            # Never hold a seat for a checkout the buyer cannot finish.
            cancel_registration(reg, reason="No payment provider selected.")
            return _bad_request("provider_required", "Choose a payment method to continue.")
        try:
            payment = _build_checkout_intent(reg, provider)
        except _ProviderUnconfigured:
            cancel_registration(reg, reason="Payment provider not configured.")
            return _server_unavailable(
                "not_configured", "Payments are not configured yet. Try again in a moment."
            )
        except _UnknownProvider:
            cancel_registration(reg, reason="Unsupported payment provider.")
            return _bad_request("unknown_provider", f"Unsupported payment provider: {provider}")
        except Exception:
            logger.exception("Checkout intent failed for registration %s/%s", reg.pk, provider)
            cancel_registration(reg, reason="The payment provider could not be reached.")
            return _server_unavailable(
                "provider_error", "Could not start the payment. Please try again."
            )
        reg.refresh_from_db()

    return JsonResponse(
        {
            "status": "ok",
            "registration": {
                "id": reg.pk,
                "status": reg.status,
                "quantity": reg.quantity,
                "total": str(reg.total),
                "unit_price": str(reg.unit_price),
                "event": {"id": event.pk, "slug": event.slug, "title": event.title},
                "tickets_purchased": int(reg.quantity),
            },
            "payment": payment,
        }
    )


@require_POST
def registration_refund_view(request: HttpRequest, pk: int):
    """Cancel one of the caller's paid registrations and refund the payment.

    Refunds close when the event starts; a registration with no collected
    payment is simply cancelled.
    """
    auth = _auth_error(request)
    if auth is not None:
        return auth

    registration = (
        EventRegistration.objects.select_related("event")
        .filter(pk=pk, user=request.user)
        .first()
    )
    if registration is None:
        return _not_found("Registration not found.")

    reason = str(_json_payload(request).get("reason") or request.POST.get("reason", ""))
    try:
        result = refund_registration(registration, reason=reason)
    except RefundError as exc:
        status = 409 if exc.code == "refund_window_closed" else 422 if exc.code == "refund_unsupported" else 502
        return JsonResponse(
            {"status": "error", "code": exc.code, "message": exc.message},
            status=status,
        )

    registration = result.registration
    return JsonResponse(
        {
            "status": "ok",
            "registration": {
                "id": registration.pk,
                "status": registration.status,
                "event": {
                    "id": registration.event.pk,
                    "slug": registration.event.slug,
                    "title": registration.event.title,
                },
                "quantity": registration.quantity,
                "total": str(registration.total),
            },
            "refund": (
                {
                    "provider": result.provider,
                    "refund_id": result.refund_id,
                    "amount": str(result.amount),
                }
                if result.refund_id
                else None
            ),
        }
    )


@require_GET
def registrations_list_view(request: HttpRequest):
    """The signed-in user's upcoming and past registrations."""
    auth = _auth_error(request)
    if auth is not None:
        return auth

    now = timezone.now()
    up_nums = {"confirmed", "pending", "waitlisted"}
    upcoming = (
        EventRegistration.objects.filter(user=request.user, status__in=up_nums)
        .select_related("event")
        .order_by("-created_at")
    )
    past = (
        EventRegistration.objects.filter(user=request.user)
        .exclude(status__in=up_nums)
        .select_related("event")
        .order_by("-created_at")
    )

    return JsonResponse(
        {
            "upcoming": [
                {
                    "id": r.pk,
                    "status": r.status,
                    "event": {
                        "id": r.event.pk,
                        "slug": r.event.slug,
                        "title": r.event.title,
                        "start_date": r.event.start_date.isoformat() if r.event.start_date else None,
                        "location": r.event.location,
                        "is_online": r.event.is_online,
                    },
                    "quantity": r.quantity,
                    "total": str(r.total),
                    "created_at": r.created_at.isoformat(),
                    "tickets_purchased": int(r.quantity),
                }
                for r in upcoming
            ],
            "past": [
                {
                    "id": r.pk,
                    "status": r.status,
                    "event": {
                        "id": r.event.pk,
                        "slug": r.event.slug,
                        "title": r.event.title,
                        "start_date": r.event.start_date.isoformat() if r.event.start_date else None,
                        "location": r.event.location,
                    },
                    "quantity": r.quantity,
                    "total": str(r.total),
                    "created_at": r.created_at.isoformat(),
                    "tickets_purchased": int(r.quantity),
                }
                for r in past
            ],
        }
    )


@require_http_methods(["GET", "POST"])
def event_analytics_view(request: HttpRequest, slug: str):
    """Organizer analytics for one event: views, checkout starts, registrations, revenue.

    GET returns the funnel plus per-day breakdown. Staff or the event organizer only.
    """
    from apps.handlers.models.manage.event import Event
    from apps.pages.events.services import increment_event_view

    auth = _auth_error(request)
    if auth is not None:
        return auth

    try:
        event = Event.objects.get(slug=slug)
    except Event.DoesNotExist:
        return _not_found("Event not found.")

    if not (request.user.is_staff or request.user.is_superuser or event.organizer_id == request.user.pk):
        return JsonResponse(
            {"status": "error", "code": "forbidden", "message": "You cannot view analytics for this event."},
            status=403,
        )

    if request.method == "GET":
        from django.db.models import Sum

        metrics = (
            event.daily_metrics.all()
            .order_by("-date")
            .values("date", "views", "checkout_starts", "registrations", "revenue")
        )
        totals = event.daily_metrics.aggregate(
            total_views=Sum("views"),
            total_checkouts=Sum("checkout_starts"),
            total_registrations=Sum("registrations"),
            total_revenue=Sum("revenue"),
        )
        return JsonResponse(
            {
                "event": {
                    "id": event.pk,
                    "slug": event.slug,
                    "title": event.title,
                    "status": event.status,
                },
                "totals": {
                    "views": totals["total_views"] or 0,
                    "checkout_starts": totals["total_checkouts"] or 0,
                    "registrations": totals["total_registrations"] or 0,
                    "revenue": str(totals["total_revenue"] or 0),
                },
                "conversion": {
                    "view_to_checkout": round(
                        (totals["total_checkouts"] or 0) / max(totals["total_views"] or 1, 1) * 100, 2
                    ),
                    "checkout_to_registration": round(
                        (totals["total_registrations"] or 0) / max(totals["total_checkouts"] or 1, 1) * 100, 2
                    ),
                },
                "by_day": [
                    {
                        "date": m["date"].isoformat(),
                        "views": m["views"],
                        "checkout_starts": m["checkout_starts"],
                        "registrations": m["registrations"],
                        "revenue": str(m["revenue"]),
                    }
                    for m in metrics
                ],
            }
        )

    return _HTTP_METHOD_NOT_ALLOWED


@require_POST
def registration_check_in_view(request: HttpRequest, pk: int):
    """Check in an attendee for a registration.

    Staff or the event organizer can mark an attendee as checked in.
    Body: {"attendee_id": <int>} or no body to check in the registration holder.
    """
    from apps.handlers.models.manage.event import Event
    from apps.pages.events.services import increment_event_view

    auth = _auth_error(request)
    if auth is not None:
        return auth

    try:
        reg = EventRegistration.objects.select_related("event").get(pk=pk)
    except EventRegistration.DoesNotExist:
        return _not_found("Registration not found.")

    if not (
        request.user.is_staff
        or request.user.is_superuser
        or reg.event.organizer_id == request.user.pk
    ):
        return JsonResponse(
            {"status": "error", "code": "forbidden", "message": "You cannot check in attendees for this event."},
            status=403,
        )

    if reg.status not in ("confirmed", "pending"):
        return _bad_request(
            "not_attending",
            "Only confirmed or pending registrations can be checked in.",
        )

    payload = _json_payload(request)
    attendee_id = payload.get("attendee_id")

    attendee = None
    if attendee_id:
        try:
            attendee = reg.attendees.get(pk=attendee_id)
        except reg.attendees.model.DoesNotExist:
            return _not_found("Attendee not found.")
    else:
        attendee = reg.attendees.first()

    if attendee is None:
        return _not_found("No attendee found to check in.")

    if attendee.checked_in_at is not None:
        return JsonResponse(
            {"status": "ok", "message": "Already checked in.", "attendee": attendee.pk}
        )

    attendee.checked_in_at = timezone.now()
    attendee.checked_in_by = request.user
    attendee.save(update_fields=["checked_in_at", "checked_in_by", "updated_at"])

    return JsonResponse(
        {
            "status": "ok",
            "message": "Attendee checked in.",
            "attendee": {
                "id": attendee.pk,
                "first_name": attendee.first_name,
                "last_name": attendee.last_name,
                "checked_in_at": attendee.checked_in_at.isoformat(),
            },
        }
    )


@require_POST
def registration_cancel_view(request: HttpRequest, pk: int):
    """Cancel one of the caller's own registrations.

    Paid registrations with ``refund=true`` are routed through the refund
    flow; free registrations are simply cancelled.
    """
    auth = _auth_error(request)
    if auth is not None:
        return auth

    try:
        reg = EventRegistration.objects.select_related("event").get(pk=pk, user=request.user)
    except EventRegistration.DoesNotExist:
        return _not_found("Registration not found.")

    payload = _json_payload(request)
    reason = str(payload.get("reason") or request.POST.get("reason", ""))
    wants_refund = bool(payload.get("refund"))

    if reg.status in ("cancelled", "refunded"):
        return JsonResponse(
            {"status": "ok", "registration": {"id": reg.pk, "status": reg.status}}
        )

    if wants_refund and reg.total > 0:
        try:
            result = refund_registration(reg, reason=reason or "Cancelled by participant.")
        except RefundError as exc:
            status = 409 if exc.code == "refund_window_closed" else 422 if exc.code == "refund_unsupported" else 502
            return JsonResponse(
                {"status": "error", "code": exc.code, "message": exc.message},
                status=status,
            )
        reg.refresh_from_db()
    else:
        cancel_registration(reg, reason=reason or "Cancelled by participant.")
        reg.refresh_from_db()

    return JsonResponse(
        {
            "status": "ok",
            "registration": {
                "id": reg.pk,
                "status": reg.status,
                "event": {
                    "id": reg.event.pk,
                    "slug": reg.event.slug,
                    "title": reg.event.title,
                },
                "quantity": reg.quantity,
                "total": str(reg.total),
                "refund": (
                    {
                        "provider": result.provider,
                        "refund_id": result.refund_id,
                        "amount": str(result.amount),
                    }
                    if "result" in locals() and result.refund_id
                    else None
                ),
            }
        }
    )


# ---------------------------------------------------------------------------
# Thin viewset-style helpers for the payments path (kept here so the events app
# owns the customer-facing route, not the payments app).
# ---------------------------------------------------------------------------

def _build_checkout_intent(registration, provider: str) -> dict | None:
    """Open a payment for *registration* and return what the browser needs.

    Returns ``None`` when the checkout completed without the buyer leaving the
    site — mock mode, where the ledger is written and completed in one step.

    Raises:
        _UnknownProvider: the provider name is not supported.
        _ProviderUnconfigured: the provider has no credentials in this
            environment (never silently mocked unless PAYMENTS_MOCK_MODE is on).
    """
    provider = (provider or "").strip().lower()
    try:
        gateway = get_gateway(provider)
    except PaymentGatewayNotConfigured as exc:
        raise _ProviderUnconfigured() from exc
    except PaymentGatewayError as exc:
        raise _UnknownProvider() from exc

    transaction, intent = start_transaction(
        provider=gateway.provider,
        amount=registration.total,
        currency=registration.currency,
        target=registration,
        metadata={"registration": registration.pk},
    )

    if isinstance(gateway, MockGateway):
        # Development-only path: the mock gateway cannot take money, so the
        # ledger is completed immediately instead of sending the buyer to a
        # fake hosted page. ``mark_completed`` fires the signals that confirm
        # the registration, exactly like a real webhook would.
        mark_completed(
            transaction,
            payment_method=f"{gateway.provider}_mock",
            metadata={"mock": True},
        )
        return None

    payload = {
        "provider": gateway.provider,
        "reference": transaction.reference,
        "client_secret": intent.client_secret or None,
        "approval_url": intent.approval_url or None,
        "hosted_checkout_url": intent.approval_url or None,
        "order_id": intent.provider_id if gateway.provider == "paypal" else None,
        "return_url": f"/events/{registration.event.slug}/?payment=success",
    }
    if gateway.provider == "stripe":
        # The publishable key is safe to expose; the browser needs it to mount
        # Stripe Elements and confirm the intent created above.
        payload["publishable_key"] = str(getattr(settings, "STRIPE_PUBLISHABLE_KEY", "") or "")
    return payload
