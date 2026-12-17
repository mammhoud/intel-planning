"""CartService — reconstructed from the learning cart view call sites.

The original service module is missing (``services/`` was an empty package);
the static/class methods below match how ``apps.learning.site.cart`` and
``apps.learning.views.cart`` use it: ``get_or_create_cart(request)``,
``get_cart_count(request)``, and ``add_item(cart, product, quantity)``.
"""

from __future__ import annotations

from django.db import transaction
from django.utils.translation import gettext_lazy as _

from apps.pages.products.models import Cart, CartItem


class CartService:
    """Stateless helpers for reading and mutating a request's cart."""

    # ── retrieval ────────────────────────────────────────────────
    @staticmethod
    def get_or_create_cart(request) -> Cart:
        """Return the cart for the logged-in user or anonymous session."""
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=user)
            return cart

        session_key = request.session.session_key or ""
        if not session_key:
            request.session.create()
            session_key = request.session.session_key or ""
        cart, _ = Cart.objects.get_or_create(
            user=None, session_key=session_key
        )
        return cart

    @staticmethod
    def get_cart_count(request) -> int:
        """Total item quantity in the request's cart."""
        cart = CartService.get_or_create_cart(request)
        return cart.total_items

    # ── mutation ─────────────────────────────────────────────────
    @staticmethod
    @transaction.atomic
    def add_item(cart: Cart, product, quantity: int = 1) -> CartItem:
        """Add (or increment) ``product`` in ``cart``.

        ``product`` may be a Course/Product-like object exposing pk, title,
        description and price attributes.
        """
        product_id = str(getattr(product, "pk", product))
        item, created = CartItem.objects.get_or_create(
            cart=cart,
            product_id=product_id,
            defaults={
                "product_name": str(getattr(product, "title", getattr(product, "name", product_id))),
                "product_description": str(getattr(product, "short_description", "") or ""),
                "price": getattr(product, "price", 0) or 0,
                "quantity": quantity,
            },
        )
        if not created:
            item.quantity += quantity
            item.save(update_fields=["quantity"])
        return item

    @staticmethod
    @transaction.atomic
    def remove_item(cart: Cart, product_id) -> bool:
        """Remove a line item; returns whether anything was deleted."""
        deleted, _ = CartItem.objects.filter(
            cart=cart, product_id=str(product_id)
        ).delete()
        return bool(deleted)

    @staticmethod
    def update_quantity(cart: Cart, product_id, quantity: int) -> CartItem | None:
        """Set the quantity for a line item (0 removes it)."""
        item = CartItem.objects.filter(cart=cart, product_id=str(product_id)).first()
        if item is None:
            return None
        if quantity <= 0:
            item.delete()
            return None
        item.quantity = quantity
        item.save(update_fields=["quantity"])
        return item
