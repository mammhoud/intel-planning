"""Events JSON API.

Mounted at ``/apis/events/`` and consumed by the Astro events pages:

    GET    /apis/events/                                  index (search/facets/archive)
    GET    /apis/events/<pk>/detail/                      one event + live seats/state
    POST   /apis/events/<pk>/checkout/                    register (+ start payment)
    POST   /apis/events/<pk>/payment/confirm/             settle a pending payment
    GET    /apis/events/registrations/                    my registrations
    POST   /apis/events/registrations/<pk>/cancel/        cancel (refund when paid)
    POST   /apis/events/registrations/<pk>/refund/        refund (alias of cancel)
    POST   /apis/events/registrations/<pk>/check-in/      staff check-in
    GET    /apis/events/payment-config/                   providers for the UI
    GET    /apis/events/organizer/                        events I may organize
    POST   /apis/events/organizer/                        create an event
    POST   /apis/events/organizer/<pk>/                   publish/cancel/update
    GET    /apis/events/organizer/<pk>/analytics/         funnel metrics
    GET    /apis/events/organizer/<pk>/tickets/           ticket tiers
    POST   /apis/events/organizer/<pk>/tickets/           create a tier
    PATCH  /apis/events/organizer/<pk>/tickets/<pk>/      update a tier
    DELETE /apis/events/organizer/<pk>/tickets/<pk>/      delete a tier
    GET    /apis/events/organizer/<pk>/registrations/     attendee sheet
    GET    /apis/events/organizer/<pk>/registrations/export/  attendee CSV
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

from apps.domain.handlers.models.manage_event import Event
from apps.events.payments import available_providers, configured_provider

from ..models import (
    SEAT_HOLDING_STATUSES,
    EventRegistration,
    RegistrationAttendee,
    TicketType,
)
from ..services import (
    create_registration,
    get_user_registrations,
    cancel_registration,
    process_refund,
)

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
    {"value": "online", "label": "Online"},
    {"value": "in_person", "label": "In person"},
    {"value": "hybrid", "label": "Hybrid"},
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


def _require_auth(request: HttpRequest) -> JsonResponse | None:
    """Return a 401 response if the user is not authenticated."""
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)
    return None


def _require_organizer(request: HttpRequest, event: Event) -> JsonResponse | None:
    """Return a 403 response if the user cannot organize this event."""
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    is_staff = request.user.is_staff

    if not is_staff:
        return JsonResponse({"error": "Not authorized to manage this event"}, status=403)
    return None


def _serialize_ticket(ticket: TicketType) -> dict:
    """Serialize a ticket type for the API."""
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
        "is_active": ticket.is_active and ticket.sales_open,
        "is_free": ticket.is_free,
        "sort_order": ticket.sort_order,
    }


def _serialize_event(event: Event, *, include_tickets: bool = False) -> dict:
    """Serialize an event for the API."""
    location_mode = "in_person"
    if event.event_type == "webinar":
        location_mode = "online"
    elif event.event_type == "hybrid" or (
        event.location
        and ("http" in event.location or "zoom" in event.location.lower() or "teams" in event.location.lower())
    ):
        location_mode = "hybrid"

    data = {
        "id": str(event.pk),
        "slug": str(event.pk),
        "title": event.title,
        "description": event.description,
        "event_type": event.event_type,
        "event_type_label": event.get_event_type_display(),
        "location_mode": location_mode,
        "location": event.location,
        "start_date": event.start_date.isoformat() if event.start_date else None,
        "end_date": event.end_date.isoformat() if event.end_date else None,
        "timezone": "UTC",
        "is_online": location_mode == "online",
        "online_join_url": "",
        "is_free": True,
        "capacity": None,
        "is_visible": event.is_visible,
        "is_active": event.is_active,
        "status": "published" if event.is_visible else "draft",
        "organizer": None,
        "tags": list(event.tags.names()),
    }

    if include_tickets:
        tickets = event.ticket_types.filter(is_active=True).order_by("sort_order", "price")
        data["tickets"] = [_serialize_ticket(t) for t in tickets]
        data["has_paid_tickets"] = any(not t.is_free for t in tickets)

    return data


# ── Public API ─────────────────────────────────────────────────────────────


@require_GET
@ensure_csrf_cookie
def events_list_view(request: HttpRequest) -> JsonResponse:
    """GET /apis/events/ — public event index with search, facets and archive."""
    qs = Event.objects.filter(is_visible=True, is_active=True).select_related().prefetch_related("tags")

    q = (request.GET.get("q") or "").strip()
    if q:
        qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q))

    event_type = request.GET.get("type")
    if event_type:
        qs = qs.filter(event_type=event_type)

    mode = request.GET.get("mode")
    if mode:
        if mode == "online":
            qs = qs.filter(event_type="webinar")
        elif mode == "in_person":
            qs = qs.exclude(event_type="webinar")

    archive = request.GET.get("archive")
    now = timezone.now()
    if archive == "true":
        qs = qs.filter(end_date__lt=now)
    elif archive == "false":
        qs = qs.filter(Q(end_date__gte=now) | Q(end_date__isnull=True))

    order = request.GET.get("order", "start_date")
    if order == "-start_date":
        qs = qs.order_by("-start_date")
    elif order == "title":
        qs = qs.order_by("title")
    else:
        qs = qs.order_by("start_date")

    try:
        page = max(int(request.GET.get("page", 1)), 1)
    except ValueError:
        page = 1
    try:
        per_page = min(int(request.GET.get("per_page", LIST_PER_PAGE)), MAX_PER_PAGE)
    except ValueError:
        per_page = LIST_PER_PAGE

    offset = (page - 1) * per_page
    total = qs.count()
    events = list(qs[offset : offset + per_page])

    return JsonResponse({
        "events": [_serialize_event(e, include_tickets=True) for e in events],
        "page": page,
        "per_page": per_page,
        "total": total,
        "total_pages": (total + per_page - 1) // per_page,
        "facets": {
            "types": EVENT_TYPE_FACETS,
            "modes": MODE_FACETS,
        },
    })


@require_GET
@ensure_csrf_cookie
def event_detail_view(request: HttpRequest, pk: str) -> JsonResponse:
    """GET /apis/events/<pk>/detail/ — one event with live seat availability."""
    try:
        event = Event.objects.select_related().prefetch_related("tags", "ticket_types").get(
            pk=pk, is_visible=True, is_active=True
        )
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    data = _serialize_event(event, include_tickets=True)
    data["seats_remaining"] = sum(
        t.seats_remaining or 0 for t in event.ticket_types.filter(is_active=True)
        if t.seats_remaining is not None
    )

    return JsonResponse(data)


@require_http_methods(["POST"])
@ensure_csrf_cookie
def event_checkout_view(request: HttpRequest, pk: str) -> JsonResponse:
    """POST /apis/events/<pk>/checkout/ — register for an event."""
    auth_error = _require_auth(request)
    if auth_error:
        return auth_error

    try:
        event = Event.objects.prefetch_related("ticket_types").get(
            pk=pk, is_visible=True, is_active=True
        )
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    payload = _json_payload(request)
    ticket_id = payload.get("ticket_id")
    quantity = int(payload.get("quantity", 1))
    contact_email = payload.get("contact_email", "").strip()

    ticket = None
    if ticket_id:
        try:
            ticket = event.ticket_types.get(pk=ticket_id, is_active=True)
        except TicketType.DoesNotExist:
            return JsonResponse({"error": "Invalid ticket type"}, status=400)

        if not ticket.sales_open:
            return JsonResponse({"error": "Ticket sales not open"}, status=400)

        if ticket.seats_remaining is not None and ticket.seats_remaining < quantity:
            return JsonResponse({"error": "Not enough seats available"}, status=400)

    existing = EventRegistration.objects.filter(
        event=event,
        user=request.user,
        status__in=SEAT_HOLDING_STATUSES,
    ).exists()
    if existing:
        return JsonResponse({"error": "You already have an active registration for this event"}, status=400)

    registration = create_registration(
        event=event,
        user=request.user,
        ticket=ticket,
        quantity=quantity,
        contact_email=contact_email,
    )

    if registration.is_free:
        return JsonResponse({
            "registration": {
                "id": registration.pk,
                "status": registration.status,
                "total": str(registration.total),
                "currency": registration.currency,
            },
            "redirect_url": None,
        })

    provider = configured_provider()
    if provider == "stripe":
        from apps.events.payments.stripe_client import create_payment_intent

        intent = create_payment_intent(registration)
        return JsonResponse({
            "registration": {
                "id": registration.pk,
                "status": registration.status,
                "total": str(registration.total),
                "currency": registration.currency,
            },
            "stripe_client_secret": intent.client_secret,
            "redirect_url": None,
        })
    elif provider == "paypal":
        from apps.events.payments.paypal_client import create_order

        approval_url = create_order(registration)
        return JsonResponse({
            "registration": {
                "id": registration.pk,
                "status": registration.status,
                "total": str(registration.total),
                "currency": registration.currency,
            },
            "approval_url": approval_url,
            "redirect_url": approval_url,
        })

    registration.status = "confirmed"
    registration.confirmed_at = timezone.now()
    registration.save(update_fields=["status", "confirmed_at", "updated_at"])

    return JsonResponse({
        "registration": {
            "id": registration.pk,
            "status": registration.status,
            "total": str(registration.total),
            "currency": registration.currency,
        },
        "redirect_url": None,
    })


@require_http_methods(["POST"])
@ensure_csrf_cookie
def event_payment_confirm_view(request: HttpRequest, pk: str) -> JsonResponse:
    """POST /apis/events/<pk>/payment/confirm/ — settle a pending payment."""
    auth_error = _require_auth(request)
    if auth_error:
        return auth_error

    payload = _json_payload(request)
    registration_id = payload.get("registration_id")

    try:
        registration = EventRegistration.objects.select_related("event").get(
            pk=registration_id, event__pk=pk, user=request.user
        )
    except EventRegistration.DoesNotExist:
        return JsonResponse({"error": "Registration not found"}, status=404)

    registration.status = "confirmed"
    registration.confirmed_at = timezone.now()
    registration.save(update_fields=["status", "confirmed_at", "updated_at"])

    return JsonResponse({
        "registration": {
            "id": registration.pk,
            "status": registration.status,
        }
    })


@require_GET
@ensure_csrf_cookie
def registrations_list_view(request: HttpRequest) -> JsonResponse:
    """GET /apis/events/registrations/ — my registrations."""
    auth_error = _require_auth(request)
    if auth_error:
        return auth_error

    status = request.GET.get("status")
    regs = get_user_registrations(request.user, status=status)

    return JsonResponse({
        "registrations": [
            {
                "id": r.pk,
                "event": {
                    "id": str(r.event.pk),
                    "slug": str(r.event.pk),
                    "title": r.event.title,
                    "start_date": r.event.start_date.isoformat() if r.event.start_date else None,
                    "location": r.event.location,
                },
                "ticket": r.ticket.name if r.ticket else "Free entry",
                "quantity": r.quantity,
                "total": str(r.total),
                "currency": r.currency,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
                "confirmed_at": r.confirmed_at.isoformat() if r.confirmed_at else None,
            }
            for r in regs
        ]
    })


@require_http_methods(["POST"])
@ensure_csrf_cookie
def registration_cancel_view(request: HttpRequest, pk: int) -> JsonResponse:
    """POST /apis/events/registrations/<pk>/cancel/ — cancel a registration."""
    auth_error = _require_auth(request)
    if auth_error:
        return auth_error

    try:
        registration = EventRegistration.objects.get(pk=pk, user=request.user)
    except EventRegistration.DoesNotExist:
        return JsonResponse({"error": "Registration not found"}, status=404)

    payload = _json_payload(request)
    reason = payload.get("reason", "Cancelled by user")

    cancel_registration(registration, actor=request.user, reason=reason)

    return JsonResponse({"status": "cancelled", "registration_id": registration.pk})


@require_http_methods(["POST"])
@ensure_csrf_cookie
def registration_refund_view(request: HttpRequest, pk: int) -> JsonResponse:
    """POST /apis/events/registrations/<pk>/refund/ — request a refund."""
    auth_error = _require_auth(request)
    if auth_error:
        return auth_error

    try:
        registration = EventRegistration.objects.get(pk=pk, user=request.user)
    except EventRegistration.DoesNotExist:
        return JsonResponse({"error": "Registration not found"}, status=404)

    if registration.total <= 0:
        return JsonResponse({"error": "Cannot refund free registration"}, status=400)

    payload = _json_payload(request)
    reason = payload.get("reason", "Refund requested by user")

    success = process_refund(registration, actor=request.user, reason=reason)

    if not success:
        return JsonResponse({"error": "Refund could not be processed"}, status=400)

    return JsonResponse({"status": "refunded", "registration_id": registration.pk})


@require_http_methods(["POST"])
@ensure_csrf_cookie
def registration_check_in_view(request: HttpRequest, pk: int) -> JsonResponse:
    """POST /apis/events/registrations/<pk>/check-in/ — staff check-in an attendee."""
    if not request.user.is_staff:
        return JsonResponse({"error": "Staff only"}, status=403)

    try:
        attendee = RegistrationAttendee.objects.select_related("registration__event").get(pk=pk)
    except RegistrationAttendee.DoesNotExist:
        return JsonResponse({"error": "Attendee not found"}, status=404)

    if attendee.checked_in_at:
        return JsonResponse({"error": "Already checked in"}, status=400)

    attendee.checked_in_at = timezone.now()
    attendee.checked_in_by = request.user
    attendee.save(update_fields=["checked_in_at", "checked_in_by"])

    return JsonResponse({
        "status": "checked_in",
        "attendee_id": attendee.pk,
        "checked_in_at": attendee.checked_in_at.isoformat(),
    })


@require_GET
@ensure_csrf_cookie
def payment_config_view(request: HttpRequest) -> JsonResponse:
    """GET /apis/events/payment-config/ — available payment providers."""
    providers = available_providers()
    configured = configured_provider()

    return JsonResponse({
        "providers": providers,
        "configured": configured,
    })


# ── Organizer API ──────────────────────────────────────────────────────────


@require_GET
@ensure_csrf_cookie
def organizer_events_view(request: HttpRequest) -> JsonResponse:
    """GET /apis/events/organizer/ — events I may organize."""
    if not request.user.is_authenticated:
        return JsonResponse({"error": "Authentication required"}, status=401)

    qs = Event.objects.filter(is_active=True).select_related().order_by("-created_at")

    return JsonResponse({
        "events": [_serialize_event(e, include_tickets=True) for e in qs],
    })


@require_http_methods(["POST"])
@ensure_csrf_cookie
def organizer_event_action_view(request: HttpRequest, pk: str) -> JsonResponse:
    """POST /apis/events/organizer/<pk>/ — publish/cancel/update an event."""
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    auth_error = _require_organizer(request, event)
    if auth_error:
        return auth_error

    payload = _json_payload(request)
    action = payload.get("action")

    if action == "publish":
        event.is_visible = True
        event.save(update_fields=["is_visible", "updated_at"])
    elif action == "cancel":
        event.is_visible = False
        event.save(update_fields=["is_visible", "updated_at"])
    elif action == "update":
        for field in [
            "title",
            "description",
            "location",
            "start_date",
            "end_date",
            "event_type",
            "is_active",
            "is_visible",
        ]:
            if field in payload:
                setattr(event, field, payload[field])
        event.save()
    else:
        return JsonResponse({"error": "Invalid action"}, status=400)

    return JsonResponse(_serialize_event(event, include_tickets=True))


@require_GET
@ensure_csrf_cookie
def event_analytics_view(request: HttpRequest, pk: str) -> JsonResponse:
    """GET /apis/events/organizer/<pk>/analytics/ — funnel metrics."""
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    auth_error = _require_organizer(request, event)
    if auth_error:
        return auth_error

    from ..models import EventDailyMetric, EventRegistration

    metrics = EventDailyMetric.objects.filter(event=event).order_by("-date")[:30]
    total_regs = EventRegistration.objects.filter(event=event).count()
    confirmed_regs = EventRegistration.objects.filter(event=event, status="confirmed").count()
    total_revenue = EventRegistration.objects.filter(event=event, status="confirmed").aggregate(
        total=Sum("total")
    )["total"] or 0

    return JsonResponse({
        "event_id": str(event.pk),
        "total_registrations": total_regs,
        "confirmed_registrations": confirmed_regs,
        "conversion_rate": round(confirmed_regs / total_regs * 100, 2) if total_regs else 0,
        "total_revenue": str(total_revenue),
        "daily_metrics": [
            {
                "date": m.date.isoformat(),
                "views": m.views,
                "checkout_starts": m.checkout_starts,
                "registrations": m.registrations,
                "revenue": str(m.revenue),
            }
            for m in metrics
        ],
    })


@require_GET
@ensure_csrf_cookie
def organizer_tickets_view(request: HttpRequest, pk: str) -> JsonResponse:
    """GET /apis/events/organizer/<pk>/tickets/ — list ticket tiers."""
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    auth_error = _require_organizer(request, event)
    if auth_error:
        return auth_error

    tickets = event.ticket_types.all().order_by("sort_order", "price")
    return JsonResponse({"tickets": [_serialize_ticket(t) for t in tickets]})


@require_http_methods(["POST"])
@ensure_csrf_cookie
def organizer_ticket_detail_view(request: HttpRequest, pk: str, ticket_pk: int) -> JsonResponse:
    """POST /apis/events/organizer/<pk>/tickets/<ticket_pk>/ — update a ticket tier."""
    try:
        event = Event.objects.get(pk=pk)
        ticket = event.ticket_types.get(pk=ticket_pk)
    except (Event.DoesNotExist, TicketType.DoesNotExist):
        return JsonResponse({"error": "Not found"}, status=404)

    auth_error = _require_organizer(request, event)
    if auth_error:
        return auth_error

    payload = _json_payload(request)
    for field in [
        "name",
        "description",
        "price",
        "currency",
        "capacity",
        "sales_start",
        "sales_end",
        "is_active",
        "sort_order",
    ]:
        if field in payload:
            setattr(ticket, field, payload[field])
    ticket.save()

    return JsonResponse(_serialize_ticket(ticket))


@require_http_methods(["DELETE"])
@ensure_csrf_cookie
def organizer_ticket_delete_view(request: HttpRequest, pk: str, ticket_pk: int) -> JsonResponse:
    """DELETE /apis/events/organizer/<pk>/tickets/<ticket_pk>/ — delete a ticket tier."""
    try:
        event = Event.objects.get(pk=pk)
        ticket = event.ticket_types.get(pk=ticket_pk)
    except (Event.DoesNotExist, TicketType.DoesNotExist):
        return JsonResponse({"error": "Not found"}, status=404)

    auth_error = _require_organizer(request, event)
    if auth_error:
        return auth_error

    ticket.delete()
    return JsonResponse({"status": "deleted"})


@require_GET
@ensure_csrf_cookie
def organizer_registrations_view(request: HttpRequest, pk: str) -> JsonResponse:
    """GET /apis/events/organizer/<pk>/registrations/ — attendee sheet."""
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    auth_error = _require_organizer(request, event)
    if auth_error:
        return auth_error

    status = request.GET.get("status")
    qs = EventRegistration.objects.filter(event=event).select_related("user", "ticket")
    if status:
        qs = qs.filter(status=status)

    return JsonResponse({
        "registrations": [
            {
                "id": r.pk,
                "user": {
                    "id": r.user.pk,
                    "email": r.user.email,
                    "name": r.user.get_full_name(),
                },
                "ticket": r.ticket.name if r.ticket else "Free entry",
                "quantity": r.quantity,
                "total": str(r.total),
                "currency": r.currency,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
                "attendees": [
                    {
                        "id": a.pk,
                        "name": str(a),
                        "email": a.email,
                        "role": a.role,
                        "checked_in": a.checked_in_at is not None,
                    }
                    for a in r.attendees.all()
                ],
            }
            for r in qs
        ]
    })


@require_GET
@ensure_csrf_cookie
def organizer_registrations_export_view(request: HttpRequest, pk: str) -> HttpResponse:
    """GET /apis/events/organizer/<pk>/registrations/export/ — attendee CSV."""
    try:
        event = Event.objects.get(pk=pk)
    except Event.DoesNotExist:
        return JsonResponse({"error": "Event not found"}, status=404)

    auth_error = _require_organizer(request, event)
    if auth_error:
        return auth_error

    qs = EventRegistration.objects.filter(event=event).select_related("user", "ticket").prefetch_related("attendees")

    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = f'attachment; filename="attendees-{event.pk}.csv"'

    writer = csv.writer(response)
    writer.writerow([
        "Registration ID", "User Email", "User Name", "Ticket", "Quantity",
        "Total", "Currency", "Status", "Created", "Attendee Name",
        "Attendee Email", "Attendee Role", "Checked In",
    ])

    for reg in qs:
        for attendee in reg.attendees.all():
            writer.writerow([
                reg.pk, reg.user.email, reg.user.get_full_name(),
                reg.ticket.name if reg.ticket else "Free entry",
                reg.quantity, reg.total, reg.currency, reg.status,
                reg.created_at.date().isoformat(),
                str(attendee), attendee.email, attendee.role,
                "Yes" if attendee.checked_in_at else "No",
            ])

    return response
