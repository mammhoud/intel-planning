"""Events JSON API.

Mounted at ``/apis/events/`` and consumed by the Astro events pages:

    GET    /apis/events/                                  index (search/facets/archive)
    GET    /apis/events/<slug>/detail/                    one event + live seats/state
    POST   /apis/events/<slug>/checkout/                  register (+ start payment)
    POST   /apis/events/<slug>/payment/confirm/           settle a pending payment
    GET    /apis/events/registrations/                    my registrations
    POST   /apis/events/registrations/<pk>/cancel/        cancel (refund when paid)
    POST   /apis/events/registrations/<pk>/refund/        refund (alias of cancel)
    POST   /apis/events/registrations/<pk>/check-in/      staff check-in
    GET    /apis/events/payment-config/                   providers for the UI
    GET    /apis/events/organizer/                        events I may organize
    POST   /apis/events/organizer/                        create an event
    POST   /apis/events/organizer/<slug>/                 publish/cancel/update
    GET    /apis/events/organizer/<slug>/analytics/       funnel metrics
    GET    /apis/events/organizer/<slug>/tickets/         ticket tiers
    POST   /apis/events/organizer/<slug>/tickets/         create a tier
    PATCH  /apis/events/organizer/<slug>/tickets/<pk>/    update a tier
    DELETE /apis/events/organizer/<slug>/tickets/<pk>/    delete a tier
    GET    /apis/events/organizer/<slug>/registrations/   attendee sheet
    GET    /apis/events/organizer/<slug>/registrations/export/  attendee CSV
"""

from __future__ import annotations

import csv
import json
import logging
from decimal import Decimal

from django.conf import settings
from django.db.models import Q, Sum
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils import timezone
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_http_methods

from apps.events import services
from apps.events.models import (
    SEAT_HOLDING_STATUSES,
    Event,
    EventRegistration,
    RegistrationAttendee,
    TicketType,
)
from apps.events.payments import available_providers, configured_provider

logger = logging.getLogger(__name__)

LIST_PER_PAGE = 12
MAX_PER_PAGE = 50

#: Profile types allowed to organize events (mirrors the profile module).
ORGANIZER_PROFILE_TYPES = {"ADM", "EMP"}

EVENT_TYPE_FACETS = [
    {"value": value, "label": label}
    for value, label in Event.EventType.choices
]
MODE_FACETS = [
    {"value": value, "label": label}
    for value, label in Event.LocationMode.choices
]


# ── Helpers ────────────────────────────────────────────────────────────────


def _json_payload(request: HttpRequest) -> dict:
    """Read a JSON body (Astro client) or the form body (HTMX fallback)."""
    if "json" in (request.content_type or ""):
        try:
            data = json.loads(request.body or b"{}")
        except (TypeError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}
    return {key: value for key, value in request.POST.items()}


def _error(code: str, message: str, status: int, extra: dict | None = None) -> JsonResponse:
    payload = {"status": "error", "code": code, "error": message, "message": message}
    if extra:
        payload["details"] = extra
    return JsonResponse(payload, status=status)


def _auth_error(request: HttpRequest) -> JsonResponse | None:
    if request.user.is_authenticated:
        return None
    return _error("auth_required", "Sign in to continue.", 401)


def _organizer_error(request: HttpRequest) -> JsonResponse | None:
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    if not _can_organize(request.user):
        return _error("forbidden", "You are not allowed to organize events.", 403)
    return None


def _profile_type(user) -> str:
    profile = getattr(user, "profile", None)
    value = getattr(profile, "profile_type", "") if profile is not None else ""
    return str(value or "").upper()


def _can_organize(user) -> bool:
    if not getattr(user, "is_authenticated", False):
        return False
    return bool(user.is_staff or _profile_type(user) in ORGANIZER_PROFILE_TYPES)


def _published_events():
    return Event.objects.filter(status=Event.EventStatus.PUBLISHED)


def _query_int(request: HttpRequest, key: str, default: int) -> int:
    try:
        return int(request.GET.get(key, default))
    except (TypeError, ValueError):
        return default


def _event_summary(event: Event) -> dict:
    """One card-sized row for the event index."""
    tickets = [ticket for ticket in event.ticket_types.all() if ticket.is_active]
    paid = [ticket for ticket in tickets if not ticket.is_free]
    lowest = min((ticket.price for ticket in paid), default=None)
    return {
        "slug": event.slug,
        "title": event.title,
        "short_description": event.short_description,
        "description": event.description,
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
        "currency": paid[0].currency if paid else getattr(settings, "EVENTS_CURRENCY", "EUR"),
        "seats_remaining": event.seats_remaining,
        "image": event.image.file.url if event.image else None,
    }


# ── Index ──────────────────────────────────────────────────────────────────


@require_GET
@ensure_csrf_cookie
def events_list_view(request: HttpRequest):
    """Public event index: search, type/mode filters, past archive, pagination."""
    queryset = _published_events().prefetch_related("ticket_types")

    query = (request.GET.get("q") or "").strip()
    if query:
        queryset = queryset.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(location__icontains=query)
        )

    event_type = (request.GET.get("type") or "").strip()
    if event_type in Event.EventType.values:
        queryset = queryset.filter(event_type=event_type)
    else:
        event_type = ""

    mode = (request.GET.get("mode") or "").strip()
    now = timezone.now()
    if mode == Event.LocationMode.ONLINE:
        queryset = queryset.filter(
            Q(event_type__in=[Event.EventType.WEBINAR, Event.EventType.HYBRID])
            | Q(is_online=True)
        ).exclude(event_type=Event.EventType.IN_PERSON)
    elif mode == Event.LocationMode.IN_PERSON:
        queryset = queryset.filter(event_type=Event.EventType.IN_PERSON)
    elif mode == Event.LocationMode.HYBRID:
        queryset = queryset.filter(event_type=Event.EventType.HYBRID)
    else:
        mode = ""

    when = (request.GET.get("when") or "upcoming").strip().lower()
    if when == "past":
        queryset = queryset.filter(start_date__lt=now).order_by("-start_date")
    elif when == "all":
        queryset = queryset.order_by("-start_date")
    else:
        when = "upcoming"
        queryset = queryset.filter(Q(start_date__gte=now) | Q(start_date__isnull=True)).order_by(
            "start_date", "title"
        )

    total = queryset.count()
    per_page = min(max(_query_int(request, "per_page", LIST_PER_PAGE), 1), MAX_PER_PAGE)
    pages = max(1, (total + per_page - 1) // per_page)
    page = min(max(_query_int(request, "page", 1), 1), pages)
    offset = (page - 1) * per_page
    rows = [_event_summary(event) for event in queryset[offset : offset + per_page]]

    return JsonResponse(
        {
            "results": rows,
            "count": total,
            "page": page,
            "pages": pages,
            "per_page": per_page,
            "filters": {"q": query, "type": event_type, "mode": mode, "when": when},
            "facets": {"types": EVENT_TYPE_FACETS, "modes": MODE_FACETS},
        }
    )


# ── Detail ─────────────────────────────────────────────────────────────────


@require_GET
@ensure_csrf_cookie
def event_detail_view(request: HttpRequest, slug: str):
    """Public read-only view of one event, enriched with the caller's status."""
    event = _published_events().filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)

    services.increment_event_view(event)

    tickets = list(
        event.ticket_types.filter(is_active=True).order_by("sort_order", "price", "name")
    )
    registration = services.active_registration_for(request.user, event)
    min_quantity = max(1, int(event.min_quantity or 1))

    return JsonResponse(
        {
            "id": str(event.pk),
            "slug": event.slug,
            "title": event.title,
            "short_description": event.short_description,
            "description": event.description,
            "body": event.body or "",
            "image": event.image.file.url if event.image else None,
            "event_type": event.event_type,
            "event_type_label": event.event_type_label,
            "location_mode": event.location_mode,
            "start_date": event.start_date.isoformat() if event.start_date else None,
            "end_date": event.end_date.isoformat() if event.end_date else None,
            "timezone": event.timezone or "UTC",
            "location": event.location,
            "is_online": event.is_online,
            "online_join_url": event.online_join_url,
            "is_free": event.is_free or event.current_price <= 0,
            "tickets": [services.serialize_ticket(ticket) for ticket in tickets],
            "min_quantity": min_quantity,
            "seats_remaining": event.seats_remaining,
            "capacity": event.capacity,
            "authenticated": bool(request.user.is_authenticated),
            "my_registration": (
                services.serialize_registration(registration) if registration else None
            ),
            "providers": available_providers(),
        }
    )


# ── Checkout ───────────────────────────────────────────────────────────────


@require_http_methods(["POST"])
def event_checkout_view(request: HttpRequest, slug: str):
    """Open a registration (and a payment intent/order when the event is paid)."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth

    event = _published_events().filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)

    payload = _json_payload(request)
    services.increment_checkout_start(event)

    origin = request.build_absolute_uri("/").rstrip("/")
    try:
        result = services.register(
            user=request.user,
            event=event,
            ticket_id=payload.get("ticket_id"),
            quantity=payload.get("quantity", 1),
            attendees=payload.get("attendees") if isinstance(payload.get("attendees"), list) else [],
            provider=str(payload.get("provider") or ""),
            return_url=f"{origin}/events/{event.slug}/?payment=success",
            cancel_url=f"{origin}/events/{event.slug}/?payment=failed",
        )
    except services.RegistrationError as exc:
        status = 401 if exc.code == "auth_required" else (409 if exc.code == "already_registered" else 400)
        return _error(exc.code, exc.message, status)

    return JsonResponse(
        {
            "status": "ok",
            "registration": services.serialize_registration(result.registration),
            "payment": result.payment.as_dict() if result.payment else None,
        }
    )


@require_http_methods(["POST"])
def event_payment_confirm_view(request: HttpRequest, slug: str):
    """Settle a pending registration after a hosted/embedded payment.

    Card and hosted-provider confirmations normally land via the provider
    webhook; this endpoint is the explicit client-side bell for the same event
    (and the default road for the ``mock`` provider).
    """
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    event = _published_events().filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)

    registration = (
        event.registrations.filter(user=request.user, status="pending")
        .order_by("-created_at")
        .first()
    )
    if registration is None:
        return _error("not_found", "No pending registration for this event.", 404)

    payload = _json_payload(request)
    registration = services.confirm_registration(
        registration, reference=str(payload.get("reference") or "")
    )
    return JsonResponse(
        {"status": "ok", "registration": services.serialize_registration(registration)}
    )


# ── My registrations ───────────────────────────────────────────────────────


@require_GET
def registrations_list_view(request: HttpRequest):
    """The signed-in participant's upcoming and past registrations."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    now = timezone.now()
    base = (
        EventRegistration.objects.filter(user=request.user)
        .select_related("event", "ticket")
        .prefetch_related("attendees")
    )
    upcoming = base.filter(
        status__in=["pending", "confirmed", "waitlisted"],
        event__start_date__gte=now,
    ).order_by("event__start_date")
    past = base.exclude(pk__in=[row.pk for row in upcoming]).order_by("-event__start_date")[:50]

    def rows(queryset):
        return [
            {
                "id": registration.pk,
                "status": registration.status,
                "event": {
                    "slug": registration.event.slug,
                    "title": registration.event.title,
                    "start_date": (
                        registration.event.start_date.isoformat()
                        if registration.event.start_date
                        else None
                    ),
                    "location": registration.event.location,
                    "is_online": registration.event.is_online,
                },
                "quantity": registration.quantity,
                "total": str(registration.total),
                "currency": registration.currency,
                "created_at": registration.created_at.isoformat(),
                "tickets_purchased": registration.quantity,
            }
            for registration in queryset
        ]

    return JsonResponse({"upcoming": rows(upcoming), "past": rows(past)})


@require_http_methods(["POST"])
def registration_cancel_view(request: HttpRequest, pk: int):
    """Cancel one of my registrations, refunding when the payment was captured."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    try:
        registration = EventRegistration.objects.select_related("event").get(
            pk=pk, user=request.user
        )
    except EventRegistration.DoesNotExist:
        return _error("not_found", "Registration not found.", 404)

    payload = _json_payload(request)
    refund = payload.get("refund", True)
    if isinstance(refund, str):
        refund = refund.lower() not in {"0", "false", "no"}
    try:
        result = services.cancel(registration=registration, refund=bool(refund))
    except services.RefundError as exc:
        return _error(exc.code, exc.message, 400)
    return JsonResponse(
        {
            "status": "ok",
            "registration": services.serialize_registration(result["registration"]),
            "refund": result["refund"],
        }
    )


@require_http_methods(["POST"])
def registration_refund_view(request: HttpRequest, pk: int):
    """Refund a registration (participant or staff)."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    queryset = EventRegistration.objects.select_related("event")
    if not request.user.is_staff:
        queryset = queryset.filter(user=request.user)
    try:
        registration = queryset.get(pk=pk)
    except EventRegistration.DoesNotExist:
        return _error("not_found", "Registration not found.", 404)

    try:
        result = services.cancel(
            registration=registration,
            refund=True,
            actor=request.user if request.user.is_staff else None,
        )
    except services.RefundError as exc:
        return _error(exc.code, exc.message, 400)
    return JsonResponse(
        {
            "status": "ok",
            "registration": services.serialize_registration(result["registration"]),
            "refund": result["refund"],
        }
    )


@require_http_methods(["POST"])
def registration_check_in_view(request: HttpRequest, pk: int):
    """Staff check-in for one attendee row (or every row on a registration)."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    queryset = EventRegistration.objects.select_related("event")
    if not request.user.is_staff:
        queryset = queryset.filter(event__organizer=request.user)
    try:
        registration = queryset.get(pk=pk)
    except EventRegistration.DoesNotExist:
        return _error("not_found", "Registration not found.", 404)

    payload = _json_payload(request)
    try:
        rows = services.check_in(
            registration=registration,
            attendee_id=payload.get("attendee_id") or None,
            actor=request.user,
        )
    except services.RefundError as exc:
        return _error(exc.code, exc.message, 400)
    return JsonResponse(
        {
            "status": "ok",
            "checked_in": [services.serialize_attendee(row) for row in rows],
            "registration": services.serialize_registration(registration),
        }
    )


# ── Organizer surface ──────────────────────────────────────────────────────


@require_http_methods(["GET", "POST"])
def organizer_events_view(request: HttpRequest):
    """List the events this account may organize, or create a new draft."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth

    if request.method == "GET":
        queryset = Event.objects.all()
        if not request.user.is_staff:
            queryset = queryset.filter(organizer=request.user)
        events = [_event_summary(event) for event in queryset.order_by("-created_at")[:100]]
        return JsonResponse(
            {
                "can_organize": _can_organize(request.user),
                "profile_type": _profile_type(request.user),
                "events": events,
            }
        )

    if not _can_organize(request.user):
        return _error("forbidden", "You are not allowed to organize events.", 403)

    payload = _json_payload(request)
    title = str(payload.get("title") or "").strip()
    if not title:
        return _error("title_required", "An event needs a title.", 400)

    event = Event(
        title=title,
        description=str(payload.get("description") or ""),
        event_type=str(payload.get("event_type") or Event.EventType.OTHER),
        location=str(payload.get("location") or ""),
        timezone=str(payload.get("timezone") or ""),
        online_join_url=str(payload.get("online_join_url") or ""),
        is_free=bool(payload.get("is_free", False)),
        organizer=request.user,
        status=Event.EventStatus.PENDING_REVIEW,
        submitted_at=timezone.now(),
    )
    capacity = payload.get("capacity")
    if capacity not in (None, ""):
        try:
            event.capacity = int(capacity)
        except (TypeError, ValueError):
            return _error("invalid_capacity", "Capacity must be a whole number.", 400)
    for field in ("start_date", "end_date"):
        raw = payload.get(field)
        if raw:
            from django.utils.dateparse import parse_datetime

            parsed = parse_datetime(str(raw))
            if parsed is None:
                return _error("invalid_date", f"{field} must be an ISO datetime.", 400)
            setattr(event, field, parsed)
    event.save()
    return JsonResponse({"status": "ok", "event": _event_summary(event)}, status=201)


@require_http_methods(["POST", "PATCH", "DELETE"])
def organizer_event_action_view(request: HttpRequest, slug: str):
    """Lifecycle + edits for an event the caller owns (staff: any event)."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth

    queryset = Event.objects.all()
    if not request.user.is_staff:
        queryset = queryset.filter(organizer=request.user)
    event = queryset.filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)

    payload = _json_payload(request)
    action = str(payload.get("action") or "").strip().lower()

    if request.method == "DELETE" or action == "delete":
        event.delete()
        return JsonResponse({"status": "ok", "deleted": True})

    if action in {"publish", "unpublish", "cancel", "submit"}:
        if action == "publish":
            event.status = Event.EventStatus.PUBLISHED
        elif action == "unpublish":
            event.status = Event.EventStatus.DRAFT
        elif action == "cancel":
            event.status = Event.EventStatus.CANCELLED
        else:
            event.status = Event.EventStatus.PENDING_REVIEW
            event.submitted_at = timezone.now()
        event.status_changed_by = request.user
        event.save()
        return JsonResponse({"status": "ok", "event": _event_summary(event), "state": event.status})

    # Plain edit: only allow the safe, editor-owned fields.
    for field in ("title", "description", "location", "timezone", "online_join_url"):
        if field in payload:
            setattr(event, field, str(payload.get(field) or ""))
    if "event_type" in payload and str(payload["event_type"]) in Event.EventType.values:
        event.event_type = str(payload["event_type"])
    if "is_free" in payload:
        event.is_free = bool(payload["is_free"])
    if "capacity" in payload:
        capacity = payload["capacity"]
        event.capacity = int(capacity) if capacity not in (None, "") else None
    event.save()
    return JsonResponse({"status": "ok", "event": _event_summary(event)})


@require_GET
def event_analytics_view(request: HttpRequest, slug: str):
    """Funnel metrics for an event the caller owns."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    queryset = Event.objects.all()
    if not request.user.is_staff:
        queryset = queryset.filter(organizer=request.user)
    event = queryset.filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)
    return JsonResponse(services.event_analytics(event))


@require_http_methods(["GET", "POST"])
def organizer_tickets_view(request: HttpRequest, slug: str):
    """Ticket tiers for an owned event (list or create)."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    queryset = Event.objects.all()
    if not request.user.is_staff:
        queryset = queryset.filter(organizer=request.user)
    event = queryset.filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)

    if request.method == "GET":
        tickets = event.ticket_types.order_by("sort_order", "price", "name")
        return JsonResponse(
            {"tickets": [services.serialize_ticket(ticket) for ticket in tickets]}
        )

    payload = _json_payload(request)
    name = str(payload.get("name") or "").strip()
    if not name:
        return _error("name_required", "A ticket needs a name.", 400)
    try:
        price = Decimal(str(payload.get("price") or "0"))
    except Exception:
        return _error("invalid_price", "Price must be a number.", 400)
    capacity = payload.get("capacity")
    ticket = TicketType.objects.create(
        event=event,
        name=name,
        description=str(payload.get("description") or ""),
        price=price,
        currency=str(payload.get("currency") or getattr(settings, "EVENTS_CURRENCY", "EUR")),
        capacity=int(capacity) if capacity not in (None, "") else None,
        is_active=bool(payload.get("is_active", True)),
        sort_order=int(payload.get("sort_order") or 0),
    )
    return JsonResponse(
        {"status": "ok", "ticket": services.serialize_ticket(ticket)}, status=201
    )


@require_http_methods(["PATCH", "DELETE"])
def organizer_ticket_detail_view(request: HttpRequest, slug: str, pk: int):
    """Update or delete one ticket tier on an owned event."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    queryset = Event.objects.all()
    if not request.user.is_staff:
        queryset = queryset.filter(organizer=request.user)
    event = queryset.filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)
    try:
        ticket = event.ticket_types.get(pk=pk)
    except TicketType.DoesNotExist:
        return _error("not_found", "Ticket not found.", 404)

    if request.method == "DELETE":
        ticket.delete()
        return JsonResponse({"status": "ok", "deleted": True})

    payload = _json_payload(request)
    for field in ("name", "description", "currency"):
        if field in payload:
            setattr(ticket, field, str(payload.get(field) or ""))
    if "price" in payload:
        try:
            ticket.price = Decimal(str(payload.get("price") or "0"))
        except Exception:
            return _error("invalid_price", "Price must be a number.", 400)
    if "capacity" in payload:
        capacity = payload["capacity"]
        ticket.capacity = int(capacity) if capacity not in (None, "") else None
    if "is_active" in payload:
        ticket.is_active = bool(payload["is_active"])
    if "sort_order" in payload:
        ticket.sort_order = int(payload.get("sort_order") or 0)
    ticket.save()
    return JsonResponse({"status": "ok", "ticket": services.serialize_ticket(ticket)})


@require_GET
def organizer_registrations_view(request: HttpRequest, slug: str):
    """The attendee sheet for an owned event."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    queryset = Event.objects.all()
    if not request.user.is_staff:
        queryset = queryset.filter(organizer=request.user)
    event = queryset.filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)

    registrations = event.registrations.select_related("ticket", "user").prefetch_related(
        "attendees"
    )
    return JsonResponse(
        {
            "event": {"slug": event.slug, "title": event.title},
            "registrations": [
                services.serialize_registration(registration) for registration in registrations
            ],
            "counts": {
                "confirmed": event.registrations.filter(status="confirmed").count(),
                "pending": event.registrations.filter(status="pending").count(),
                "waitlisted": event.registrations.filter(status="waitlisted").count(),
                "seats_sold": int(
                    event.registrations.filter(status__in=SEAT_HOLDING_STATUSES).aggregate(
                        total=Sum("quantity")
                    )["total"]
                    or 0
                ),
            },
        }
    )


@require_GET
def organizer_registrations_export_view(request: HttpRequest, slug: str):
    """Attendee CSV for an owned event."""
    unauth = _auth_error(request)
    if unauth is not None:
        return unauth
    queryset = Event.objects.all()
    if not request.user.is_staff:
        queryset = queryset.filter(organizer=request.user)
    event = queryset.filter(slug=slug).first()
    if event is None:
        return _error("not_found", "Event not found.", 404)

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="{event.slug}-attendees.csv"'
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
            "attendee_first_name",
            "attendee_last_name",
            "attendee_email",
            "checked_in_at",
        ]
    )
    for registration in event.registrations.prefetch_related("attendees"):
        attendees = list(registration.attendees.all()) or [None]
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
                    attendee.first_name if attendee else "",
                    attendee.last_name if attendee else "",
                    attendee.email if attendee else "",
                    attendee.checked_in_at.isoformat() if attendee and attendee.checked_in_at else "",
                ]
            )
    return response


# ── Payment config ─────────────────────────────────────────────────────────


@require_GET
def payment_config_view(request: HttpRequest):
    """Which payment providers the checkout UI may offer."""
    return JsonResponse(
        {
            "providers": available_providers(),
            "default_provider": configured_provider(),
            "currency": getattr(settings, "EVENTS_CURRENCY", "EUR"),
        }
    )


__all__ = [
    "RegistrationAttendee",
    "event_analytics_view",
    "event_checkout_view",
    "event_detail_view",
    "event_payment_confirm_view",
    "events_list_view",
    "organizer_event_action_view",
    "organizer_events_view",
    "organizer_registrations_export_view",
    "organizer_registrations_view",
    "organizer_ticket_detail_view",
    "organizer_tickets_view",
    "payment_config_view",
    "registration_cancel_view",
    "registration_check_in_view",
    "registration_refund_view",
    "registrations_list_view",
]
