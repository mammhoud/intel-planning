"""Ecomm services — checkout capture and order notifications live here.

Both checkout roads (the HTML form at ``/components/ecomm/checkout/`` and the
JSON API at ``/apis/ecomm/checkout/``) snapshot the cart exactly the same way,
so the transaction lives here once. Views stay presentation: parse → call →
redirect / render.

Payment is started through the same provider helper as event ticketing, so a
local/test checkout is a real payment call (``mock`` captures immediately) and
production can select Stripe/PayPal with ``ECOMM_PAYMENT_PROVIDER`` without
changing the checkout contract. Confirmation mail is best-effort: a broker or
SMTP outage must never roll back a captured order.
"""

from __future__ import annotations

import logging
import uuid

from django.conf import settings
from django.db import transaction

from apps.events.payments import create_payment

from .models import Cart, Order

__all__ = [
    "capture_order_from_cart",
    "notify_order_confirmation",
    "remember_order",
]

logger = logging.getLogger(__name__)


def remember_order(request, order: Order) -> None:
    """Keep guest order access scoped to the checkout session.

    Order detail used to be public for every pending order. Keeping the IDs on
    the session gives the guest who just checked out a working receipt link
    without exposing other people's orders.
    """
    session = getattr(request, "session", None)
    if session is None or order is None:
        return
    ids = [pk for pk in session.get("ecomm_order_ids", []) if pk != order.pk]
    session["ecomm_order_ids"] = ([order.pk, *ids])[:20]


def notify_order_confirmation(order: Order) -> None:
    """Send the order receipt now, or queue it when a broker is available.

    The direct path is deliberate: local development has no Redis broker, and
    a checkout must still produce the confirmation message that the UI and
    Playwright journey assert. The queued path is used when its backend is
    healthy; any enqueue failure falls back to synchronous mail.
    """
    if order is None or not order.email:
        return
    try:
        from plugins.workers.email_tasks import (
            send_order_confirmation,
            send_order_confirmation_now,
        )

        try:
            send_order_confirmation.send(order.pk)
            return
        except Exception as exc:  # broker unavailable in local/dev
            logger.warning(
                "order %s confirmation enqueue failed (%s); sending directly",
                order.pk,
                exc,
            )
        send_order_confirmation_now(order.pk)
    except Exception:
        # An email failure must not turn a successful checkout into an error
        # the customer sees; the order row remains the source of truth.
        logger.exception("order %s confirmation notification failed", order.pk)


@transaction.atomic
def capture_order_from_cart(cart: Cart, *, user=None, email: str = "") -> Order | None:
    """Snapshot *cart* as an order, take payment, and empty it.

    Returns ``None`` for an empty cart so each caller can decide its own
    response (HTML redirect vs JSON 400) without duplicating the check. The
    order stores the price at capture time, never a live product pointer.

    ``PaymentGatewayNotConfigured`` / ``PaymentGatewayError`` propagate to the
    caller, which turns them into a visible checkout error; no order row is
    created unless the provider call succeeds.
    """
    items = list(cart.items.select_related("product", "course"))
    if not items:
        return None

    total = cart.total()
    currency = cart.currency
    provider = str(getattr(settings, "ECOMM_PAYMENT_PROVIDER", "mock") or "mock").lower()
    reference = f"order-{cart.pk}-{uuid.uuid4().hex[:16]}"
    handle = create_payment(
        provider=provider,
        amount=total,
        currency=currency,
        reference=reference,
        email=email or getattr(user, "email", "") or "",
        description=f"Custom Platforms order ({len(items)} line(s))",
    )
    status = Order.PAID if handle.status == "captured" else Order.PENDING

    order = Order.objects.create(
        user=user if getattr(user, "is_authenticated", False) else None,
        email=email or "",
        status=status,
        total=total,
        payment_provider=handle.provider,
        payment_reference=handle.reference,
    )
    order.items.bulk_create(
        [
            order.items.model(
                order=order,
                product=item.product,
                course=item.course,
                quantity=item.quantity,
                unit_price=item.unit_price(),
            )
            for item in items
        ]
    )
    cart.clear()
    return order
