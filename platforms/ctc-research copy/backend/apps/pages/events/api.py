"""Public JSON API for the events surface (served under ``/apis/events/``).

Contract with the Astro frontend:

- ``GET  /apis/events/<slug>/``                 event detail + tickets + my registration
- ``POST /apis/events/<slug>/checkout/``        create registration (+ start payment)
- ``GET  /apis/events/registrations/``          the signed-in user's registrations
- ``POST /apis/events/registrations/<id>/cancel/``  cancel (optionally refund)

Rules honoured here:

- Anonymous checkout gets **401 + login_url** so the frontend can open the
  login modal and round-trip back (``?next=``).
- Amounts are never read from the request body — ``services.registrations``
  computes them from the ticket row.
- CSRF stays on: the browser posts the ``csrftoken`` cookie like every other
  session-authenticated write on this site.
"""

from __future__ import annotations

import json
import logging
from typing import Any

from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.utils.translation import gettext as _
from django.views import View
from django.views.decorators.csrf import ensure_csrf_cookie

from apps.handlers.models.manage.event import Event
from apps.payments.gateways import (
    PaymentGatewayError,
    PaymentGatewayNotConfigured,
)
from apps.payments.services import start_transaction
from apps.payments.services.transactions import mark_completed

from .models import EventRegistration, TicketType
from .services import (
    MAX_QUANTITY,
    RegistrationError,
    active_registration_for,
    cancel,
    register,
    registrations_for,
)

logger = logging.getLogger(__name__)

PAY_PROVIDERS = ("stripe", "paypal")


# ── Serialization ──────────────────────────────────────────────────────
def serialize_ticket(ticket: TicketType) -> dict[str, Any]:
    return {
        "id": ticket.pk,
        "name": ticket.name,
        "description": ticket.description,
        "price": str(ticket.price),
        "currency": ticket.currency,
        "capacity": ticket.capacity,
        "seats_remaining": ticket.seats_remaining,
        "is_free": ticket.is_free,
        "sales_open": ticket.sales_open,
    }


def serialize_registration(reg: EventRegistration) -> dict[str, Any]:
    event = reg.event
    return {
        "id": reg.pk,
        "status": reg.status,
        "event": event.slug,
        "event_title": event.title,
        "event_start": event.start_date.isoformat() if event.start_date else None,
        "event_end": event.end_date.isoformat() if event.end_date else None,
        "event_location": event.location,
        "ticket": reg.ticket.name if reg.ticket_id else None,
        "quantity": reg.quantity,
        "unit_price": str(reg.unit_price),
        "total": str(reg.total),
        "currency": reg.currency,
        "contact_email": reg.contact_email,
        "created_at": reg.created_at.isoformat(),
        "confirmed_at": reg.confirmed_at.isoformat() if reg.confirmed_at else None,
        "attendees": [
            {
                "first_name": a.first_name,
                "last_name": a.last_name,
                "email": a.email,
                "role": a.role,
            }
            for a in reg.attendees.all()
        ],
    }


def _event_payload(event: Event, request: HttpRequest, language: str = "") -> dict[str, Any]:
    translation = None
    if language:
        translation = event.translations.filter(language=language).first()
    tickets = [serialize_ticket(t) for t in event.ticket_types.filter(is_active=True)]
    mine = active_registration_for(request.user, event)
    is_free = not tickets or all(t["is_free"] for t in tickets)
    return {
        "slug": event.slug,
        "title": translation.title if translation and translation.title else event.title,
        "description": (
            translation.description
            if translation and translation.description
            else event.description
        ),
        "event_type": event.event_type,
        "event_type_label": event.get_event_type_display(),
        "location": (
            translation.location if translation and translation.location else event.location
        ),
        "start_date": event.start_date.isoformat() if event.start_date else None,
        "end_date": event.end_date.isoformat() if event.end_date else None,
        "is_free": is_free,
        "tickets": tickets,
        "my_registration": serialize_registration(mine) if mine else None,
        "authenticated": request.user.is_authenticated,
    }


def _registration_error(exc: RegistrationError) -> JsonResponse:
    status = 401 if exc.code == "auth_required" else 400
    return JsonResponse({"error": exc.message, "code": exc.code}, status=status)


def _auth_required(request: HttpRequest) -> JsonResponse:
    next_url = request.get_full_path()
    return JsonResponse(
        {
            "error": _("Sign in to continue."),
            "code": "auth_required",
            "login_url": f"{reverse('accounts:login')}?next={next_url}",
        },
        status=401,
    )


def _body(request: HttpRequest) -> dict:
    if request.content_type and "json" in request.content_type:
        try:
            data = json.loads(request.body or "{}")
            return data if isinstance(data, dict) else {}
        except (TypeError, ValueError):
            return {}
    return dict(request.POST)


# ── Views ──────────────────────────────────────────────────────────────
@ensure_csrf_cookie
def event_detail_api(request: HttpRequest, slug: str) -> JsonResponse:
    """GET the public event detail the Astro ``/events/[slug]/`` page renders."""
    event = get_object_or_404(Event, slug=slug, is_active=True, is_visible=True)
    language = str(request.GET.get("lang", "") or "")
    return JsonResponse(_event_payload(event, request, language=language))


@ensure_csrf_cookie
def registrations_api(request: HttpRequest) -> JsonResponse:
    """GET the signed-in user's registrations, split upcoming/past."""
    if not request.user.is_authenticated:
        return _auth_required(request)
    upcoming, past = registrations_for(request.user)
    return JsonResponse(
        {
            "upcoming": [serialize_registration(r) for r in upcoming],
            "past": [serialize_registration(r) for r in past],
        }
    )


@method_decorator(ensure_csrf_cookie, name="dispatch")
class EventCheckoutView(View):
    """POST: create the registration, then start the provider payment."""

    http_method_names = ["post"]

    def post(self, request: HttpRequest, slug: str) -> JsonResponse:
        if not request.user.is_authenticated:
            return _auth_required(request)

        event = get_object_or_404(Event, slug=slug, is_active=True, is_visible=True)
        payload = _body(request)

        # ── Ticket + quantity (amounts never come from the client) ─────
        ticket = None
        ticket_id = payload.get("ticket_id")
        active_tickets = event.ticket_types.filter(is_active=True)
        if ticket_id in (None, "", 0, "0"):
            if active_tickets.exists():
                return JsonResponse(
                    {"error": _("Choose a ticket."), "code": "ticket_required"},
                    status=400,
                )
        else:
            ticket = get_object_or_404(TicketType, pk=ticket_id, event=event)

        try:
            quantity = int(payload.get("quantity", 1))
        except (TypeError, ValueError):
            quantity = 0

        attendees = payload.get("attendees")
        if attendees is not None and not isinstance(attendees, list):
            attendees = None

        # ── Create the registration under the capacity rules ───────────
        try:
            registration = register(
                user=request.user,
                event=event,
                ticket=ticket,
                quantity=quantity,
                attendees=attendees,
                contact_email=str(payload.get("contact_email", "") or ""),
            )
        except RegistrationError as exc:
            return _registration_error(exc)

        if registration.status == "waitlisted":
            # No seat → nothing to charge; the UI shows the waitlist state.
            return JsonResponse(
                {"registration": serialize_registration(registration), "payment": None}
            )

        if registration.total <= 0 or registration.status == "confirmed":
            # Free entry — confirmed already, no provider involved.
            return JsonResponse(
                {"registration": serialize_registration(registration), "payment": None}
            )

        # ── Paid: start the payment with the chosen provider ───────────
        provider = str(payload.get("provider") or settings.PAYMENTS_DEFAULT_PROVIDER).lower()
        if provider not in PAY_PROVIDERS:
            cancel(registration, reason="Unknown payment provider.")
            return JsonResponse(
                {"error": _("Unsupported payment provider."), "code": "unknown_provider"},
                status=400,
            )

        return_url = request.build_absolute_uri(f"/events/{event.slug}/?payment=success")
        cancel_url = request.build_absolute_uri(f"/events/{event.slug}/?payment=cancelled")

        try:
            transaction, intent = start_transaction(
                provider=provider,
                amount=registration.total,
                currency=registration.currency,
                target=registration,
                metadata={"event": event.slug, "registration": registration.pk},
                return_url=return_url,
                cancel_url=cancel_url,
            )
        except PaymentGatewayNotConfigured as exc:
            # The provider cannot take money here — release the seat so a
            # retry (possibly another provider) starts from a clean state.
            cancel(registration, reason="Payments are not configured.")
            logger.error("Checkout for %s failed: %s", event.slug, exc)
            return JsonResponse(
                {"error": _("Payments are not configured yet."), "code": "not_configured"},
                status=503,
            )
        except PaymentGatewayError as exc:
            cancel(registration, reason="Payment could not be started.")
            logger.error("Checkout for %s failed: %s", event.slug, exc)
            return JsonResponse(
                {"error": _("The payment could not be started."), "code": "payment_error"},
                status=502,
            )

        # Local development: there is no provider to call back, so the mock
        # completes the payment immediately (logged loudly by mark_completed).
        if getattr(settings, "PAYMENTS_MOCK_MODE", False):
            mark_completed(transaction, payment_method=provider)
            registration.refresh_from_db()
            return JsonResponse(
                {"registration": serialize_registration(registration), "payment": None}
            )

        payment: dict[str, Any] = {
            "provider": provider,
            "reference": transaction.reference,
            "amount": str(transaction.amount),
            "currency": transaction.currency,
        }
        if provider == "stripe":
            payment["client_secret"] = intent.client_secret
            payment["publishable_key"] = getattr(settings, "STRIPE_PUBLISHABLE_KEY", "")
            payment["return_url"] = return_url
        else:
            payment["approval_url"] = intent.approval_url
            payment["return_url"] = return_url

        return JsonResponse(
            {"registration": serialize_registration(registration), "payment": payment}
        )


@method_decorator(ensure_csrf_cookie, name="dispatch")
class RegistrationCancelView(View):
    """POST: cancel own registration; optionally refund a paid one."""

    http_method_names = ["post"]

    def post(self, request: HttpRequest, pk: int) -> JsonResponse:
        if not request.user.is_authenticated:
            return _auth_required(request)

        registration = get_object_or_404(EventRegistration, pk=pk, user=request.user)
        payload = _body(request)

        if registration.status in {"cancelled", "refunded"}:
            # Idempotent: providers and double-clicks both land here.
            return JsonResponse({"registration": serialize_registration(registration)})

        wants_refund = bool(payload.get("refund"))
        reason = str(payload.get("reason", "") or "")[:500]

        if wants_refund and registration.completed_payment is not None:
            try:
                _refund(registration)
            except PaymentGatewayNotConfigured as exc:
                return JsonResponse(
                    {"error": _("Payments are not configured yet."), "code": "not_configured"},
                    status=503,
                )
            except PaymentGatewayError as exc:
                logger.error("Refund failed for %s: %s", registration.pk, exc)
                return JsonResponse(
                    {"error": _("The refund could not be issued."), "code": "refund_failed"},
                    status=502,
                )
            registration.refresh_from_db()
            return JsonResponse({"registration": serialize_registration(registration)})

        cancel(registration, reason=reason or "Cancelled by participant.")
        registration.refresh_from_db()
        return JsonResponse({"registration": serialize_registration(registration)})


def _refund(registration: EventRegistration) -> None:
    """Issue a full refund through the gateway and book it on the ledger.

    The ``payment_refunded`` signal then flips the registration to
    ``refunded`` — one transition, owned by the payments side.
    """
    from apps.payments.gateways import get_gateway
    from apps.payments.services import record_refund

    transaction = registration.completed_payment
    if transaction is None:  # pragma: no cover - guarded by the caller
        return
    gateway = get_gateway(transaction.provider)

    if transaction.provider == "paypal":
        capture_id = (transaction.metadata or {}).get("capture_id", "")
        if not capture_id:
            capture_id = gateway.find_capture_id(transaction.transaction_id)
        result = gateway.refund_payment(capture_id)
    else:
        result = gateway.refund_payment(transaction.transaction_id)

    refund_id = str(result.get("id") or "")
    record_refund(
        transaction,
        refund_id=refund_id or f"manual-{registration.pk}",
        amount=transaction.amount,
        status="completed",
        reason="Registration cancelled.",
    )


__all__ = [
    "EventCheckoutView",
    "RegistrationCancelView",
    "event_detail_api",
    "registrations_api",
    "serialize_registration",
    "serialize_ticket",
    "MAX_QUANTITY",
]
