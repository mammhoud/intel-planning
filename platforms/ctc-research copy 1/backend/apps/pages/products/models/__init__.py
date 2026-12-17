"""Products & cart models — best-effort reconstruction (no migrations survive).

``apps/pages/products/migrations`` is empty in this checkout; the ``Cart`` /
``CartItem`` schema below is reconstructed from ``admin.py`` (fieldsets and
inlines) and the ``CartService`` call sites in the learning cart views.
Restore the original migration 0001 when available and re-run
``makemigrations`` to reconcile.
"""

from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class Cart(models.Model):
    """A user- or session-scoped shopping cart."""

    id = models.UUIDField(
        default=uuid.uuid4, primary_key=True, editable=False, verbose_name=_("ID"),
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, null=True, blank=True,
        related_name="carts", verbose_name=_("User"),
    )
    session_key = models.CharField(
        max_length=64, blank=True, default="", db_index=True, verbose_name=_("Session Key"),
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("Created"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("Updated"))

    class Meta:
        verbose_name = _("Cart")
        verbose_name_plural = _("Carts")
        ordering = ["-updated_at"]

    def __str__(self) -> str:
        who = self.user or self.session_key or "anonymous"
        return f"Cart ({who})"

    @property
    def total_items(self) -> int:
        return sum(item.quantity for item in self.items.all())

    @property
    def total_price(self):
        from decimal import Decimal

        return sum(
            (item.price or Decimal("0")) * item.quantity for item in self.items.all()
        )


class CartItem(models.Model):
    """A line item inside a cart (product snapshot data kept denormalised)."""

    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items", verbose_name=_("Cart"))
    product_id = models.CharField(max_length=64, db_index=True, verbose_name=_("Product ID"))
    product_name = models.CharField(max_length=255, verbose_name=_("Product Name"))
    product_description = models.TextField(blank=True, default="", verbose_name=_("Product Description"))
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name=_("Price"))
    quantity = models.PositiveIntegerField(default=1, verbose_name=_("Quantity"))
    added_at = models.DateTimeField(default=timezone.now, verbose_name=_("Added"))

    class Meta:
        verbose_name = _("Cart Item")
        verbose_name_plural = _("Cart Items")
        ordering = ["added_at"]

    def __str__(self) -> str:
        return f"{self.quantity} × {self.product_name}"

    @property
    def total_price(self):
        return (self.price or 0) * self.quantity
