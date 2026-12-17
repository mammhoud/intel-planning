"""Transactional models — cart (session or account) and orders."""

from __future__ import annotations

from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _

__all__ = ["Cart", "CartItem", "Order", "OrderItem"]


class Cart(models.Model):
    """A cart belongs to a signed-in user OR an anonymous session key."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cart",
        verbose_name=_("user"),
    )
    session_key = models.CharField(
        _("session key"), max_length=64, blank=True, default="", db_index=True
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        app_label = "ecomm"
        verbose_name = _("cart")
        verbose_name_plural = _("carts")

    def __str__(self) -> str:
        owner = self.user or self.session_key or "anon"
        return f"Cart({owner}, {self.count()} items)"

    # ── helpers ────────────────────────────────────────────────────────
    @classmethod
    def for_request(cls, request) -> "Cart":
        """Get or create the cart for the current user/session."""
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated:
            cart, _ = cls.objects.get_or_create(user=user)
            return cart
        key = getattr(request, "session", None).session_key if request.session else None
        if not key:
            request.session.create()
            key = request.session.session_key
        # Remember the pre-login key: login cycles the session key, and the
        # user_logged_in receiver needs this value to merge the guest cart.
        request.session["ecomm_cart_session_key"] = key
        cart, _ = cls.objects.get_or_create(session_key=key or "")
        return cart

    def count(self) -> int:
        return sum(item.quantity for item in self.items.all())

    @property
    def currency(self) -> str:
        """The cart's display currency.

        The catalog has one unified currency, but products can technically
        carry a per-row code. Use that row value when every line agrees;
        otherwise fall back to the configured catalog currency so the cart and
        the eventual order never claim different currencies. Course lines carry
        their own catalog currency, so they participate in the same rollup.
        """
        currencies = set()
        for item in self.items.select_related("product", "course"):
            code = ""
            if item.product_id is not None:
                code = item.product.currency or ""
            elif item.course_id is not None:
                code = getattr(item.course, "currency", "") or ""
            if code:
                currencies.add(code.upper())
        if len(currencies) == 1:
            return currencies.pop()
        from apps.content.models.settings import catalog_currency  # noqa: PLC0415

        return catalog_currency()

    def total(self) -> Decimal:
        return sum(
            (item.unit_price() * item.quantity for item in self.items.all()),
            Decimal("0.00"),
        )

    def clear(self) -> None:
        self.items.all().delete()


class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        "content.Product",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cart_items",
        verbose_name=_("product"),
    )
    course = models.ForeignKey(
        "learning.Course",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="cart_items",
        verbose_name=_("course"),
    )
    quantity = models.PositiveIntegerField(_("quantity"), default=1)

    class Meta:
        app_label = "ecomm"
        unique_together = [("cart", "product"), ("cart", "course")]
        verbose_name = _("cart item")
        verbose_name_plural = _("cart items")

    def __str__(self) -> str:
        return f"{self.quantity}× {self.product or self.course}"

    def unit_price(self):
        if self.course_id is not None:
            return self.course.price or Decimal("0.00")
        return self.product.price or Decimal("0.00")

    @property
    def line_total(self):
        return self.unit_price() * self.quantity

    @property
    def title(self) -> str:
        target = self.course if self.course_id is not None else self.product
        return getattr(target, "title", "") or ""

    @property
    def href(self) -> str:
        target = self.course if self.course_id is not None else self.product
        try:
            return target.get_absolute_url() if target is not None else ""
        except Exception:
            return ""

    @property
    def line_key(self):
        """Stable per-line key: the course id for course lines, else product id."""
        return self.course_id if self.course_id is not None else self.product_id

    @property
    def update_path(self) -> str:
        """The HTML cart mutation endpoint for this line kind."""
        if self.course_id is not None:
            return f"/components/ecomm/update-course/{self.course_id}/"
        return f"/components/ecomm/update/{self.product_id}/"


class Order(models.Model):
    """Captured at checkout, with the payment provider's reference kept."""

    PENDING = "pending"
    PAID = "paid"
    SHIPPED = "shipped"
    CANCELLED = "cancelled"
    STATUS_CHOICES = [
        (PENDING, _("Pending")),
        (PAID, _("Paid")),
        (SHIPPED, _("Shipped")),
        (CANCELLED, _("Cancelled")),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name=_("user"),
    )
    email = models.EmailField(_("email"), blank=True, default="")
    status = models.CharField(
        _("status"), max_length=20, choices=STATUS_CHOICES, default=PENDING, db_index=True
    )
    total = models.DecimalField(_("total"), max_digits=10, decimal_places=2, default=0)
    payment_provider = models.CharField(
        _("payment provider"), max_length=40, blank=True, default=""
    )
    payment_reference = models.CharField(
        _("payment reference"), max_length=255, blank=True, default=""
    )
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        app_label = "ecomm"
        ordering = ["-created_at"]
        verbose_name = _("order")
        verbose_name_plural = _("orders")

    def __str__(self) -> str:
        return f"Order #{self.pk} ({self.get_status_display()})"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(
        "content.Product", on_delete=models.PROTECT, null=True, blank=True, related_name="order_items"
    )
    course = models.ForeignKey(
        "learning.Course", on_delete=models.PROTECT, null=True, blank=True, related_name="order_items"
    )
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        app_label = "ecomm"
        verbose_name = _("order item")
        verbose_name_plural = _("order items")

    def __str__(self) -> str:
        return f"{self.quantity}× {self.product or self.course}"

    @property
    def line_total(self):
        return self.unit_price * self.quantity

    @property
    def title(self) -> str:
        target = self.course if self.course_id is not None else self.product
        return getattr(target, "title", "") or ""

    @property
    def href(self) -> str:
        target = self.course if self.course_id is not None else self.product
        try:
            return target.get_absolute_url() if target is not None else ""
        except Exception:
            return ""
