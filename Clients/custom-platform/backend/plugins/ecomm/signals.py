"""Bridge an anonymous storefront cart to the account on sign-in.

A visitor can add products before signing in. The ecomm cart is keyed by the
Django session, while a signed-in cart is keyed by the user, so without this
receiver the guest cart silently disappears at login. The receiver merges the
session cart once, keeps the largest sensible quantity per product, and
removes the now-orphaned session cart.
"""

from __future__ import annotations

from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver

from .models import Cart


@receiver(user_logged_in, dispatch_uid="ecomm.merge_session_cart_on_login")
def merge_session_cart_on_login(sender, request, user, **kwargs):
    if request is None or user is None:
        return

    session = getattr(request, "session", None)
    if session is None:
        return

    # ``Cart.for_request`` records the pre-login session key in session data,
    # because allauth/Django cycle the session key during login. Reading that
    # key is what lets us find the cart after the cycle.
    session_key = session.get("ecomm_cart_session_key")
    if not session_key:
        return

    session_cart = (
        Cart.objects.filter(session_key=session_key, user__isnull=True)
        .prefetch_related("items__product", "items__course")
        .first()
    )
    if session_cart is None:
        session.pop("ecomm_cart_session_key", None)
        return

    user_cart, _created = Cart.objects.get_or_create(user=user)
    for item in session_cart.items.all():
        line_key = (
            {"course": item.course}
            if item.course_id is not None
            else {"product": item.product}
        )
        existing, created = user_cart.items.get_or_create(
            **line_key,
            defaults={"quantity": item.quantity},
        )
        if not created:
            existing.quantity += item.quantity
            existing.save(update_fields=["quantity"])

    session_cart.delete()
    session.pop("ecomm_cart_session_key", None)
