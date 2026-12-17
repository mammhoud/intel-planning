"""Concrete LMS coupon models built on locally-defined abstract bases.

The original file inherited these bases from ``django_fusion.models.coupon``,
a shared-framework module that is absent from the installed django-fusion in
this checkout. The abstract bases below are reconstructed from
``apps/domain/migrations/0001_initial.py`` (the migration's full Coupon /
CouponUsage field set) so the concrete models keep the exact same schema and
the migration-serialized default callable stays importable.
"""

import string

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from wagtail.admin.panels import FieldPanel, FieldRowPanel, MultiFieldPanel

COUPON_CODE_CHARS = string.ascii_uppercase + string.digits
COUPON_CODE_LENGTH = 10


def generate_coupon_code() -> str:
    """Generate a random unique alphanumeric coupon code."""
    import secrets

    return "".join(secrets.choice(COUPON_CODE_CHARS) for _ in range(COUPON_CODE_LENGTH))


# Keep the migration-serialized callable importable for existing databases.
_generate_code = generate_coupon_code


class AbstractCoupon(models.Model):
    """Admin-managed coupon (schema reconstructed from migration 0001)."""

    code = models.CharField(
        max_length=50,
        unique=True,
        default=_generate_code,
        verbose_name=_("Coupon Code"),
        help_text=_("Unique alphanumeric code. Auto-generated if blank."),
    )
    name = models.CharField(
        max_length=255,
        blank=True,
        default="",
        verbose_name=_("Description"),
        help_text=_("Internal description for this coupon."),
    )
    discount_type = models.CharField(
        max_length=20,
        default="percentage",
        choices=[
            ("percentage", _("Percentage (%)")),
            ("fixed", _("Fixed Amount")),
        ],
        verbose_name=_("Discount Type"),
    )
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name=_("Discount Value"),
        help_text=_("Percentage (0-100) or fixed amount depending on type."),
    )
    max_discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name=_("Max Discount Cap"),
        help_text=_("Maximum discount amount for percentage coupons. Leave blank for no cap."),
    )
    is_active = models.BooleanField(default=True, verbose_name=_("Active"))
    valid_from = models.DateTimeField(default=timezone.now, verbose_name=_("Valid From"))
    valid_until = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name=_("Valid Until"),
        help_text=_("Leave blank for no expiry."),
    )
    max_uses = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Max Total Uses"),
        help_text=_("Maximum total redemptions. 0 = unlimited."),
    )
    max_uses_per_user = models.PositiveIntegerField(
        default=1,
        verbose_name=_("Max Uses Per User"),
        help_text=_("Maximum times a single user can use this coupon."),
    )
    times_used = models.PositiveIntegerField(
        default=0,
        verbose_name=_("Times Used"),
        help_text=_("Auto-incremented. Do not edit manually."),
    )
    minimum_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        verbose_name=_("Minimum Order Amount"),
        help_text=_("Minimum cart/course price required to apply this coupon."),
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class AbstractCouponUsage(models.Model):
    """Per-user coupon usage record (schema reconstructed from migration 0001)."""

    used_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        abstract = True


class Coupon(AbstractCoupon):
    """Admin-managed LMS coupon."""

    panels = [
        MultiFieldPanel([FieldPanel("code"), FieldPanel("name"), FieldPanel("is_active")], heading=_("Identity")),
        MultiFieldPanel([
            FieldRowPanel([FieldPanel("discount_type"), FieldPanel("discount_value")]),
            FieldPanel("max_discount_amount"),
            FieldPanel("minimum_order_amount"),
        ], heading=_("Discount")),
        MultiFieldPanel([
            FieldRowPanel([FieldPanel("valid_from"), FieldPanel("valid_until")]),
        ], heading=_("Validity Period")),
        MultiFieldPanel([
            FieldRowPanel([FieldPanel("max_uses"), FieldPanel("max_uses_per_user")]),
            FieldPanel("times_used"),
        ], heading=_("Usage Limits")),
    ]

    class Meta:
        app_label = "shared"
        verbose_name = _("Coupon")
        verbose_name_plural = _("Coupons")
        ordering = ["-is_active", "-created_at"]

    def __str__(self):
        if self.discount_type == "percentage":
            return f"{self.code} — {self.discount_value}% off"
        return f"{self.code} — ${self.discount_value} off"

    def clean(self):
        """Percentage coupons cannot discount more than the full amount."""
        super().clean()
        if (
            self.discount_type == "percentage"
            and self.discount_value is not None
            and float(self.discount_value) > 100
        ):
            from django.core.exceptions import ValidationError

            raise ValidationError(
                {"discount_value": _("Percentage discounts cannot exceed 100.")}
            )

    def calculate_discount(self, order_amount) -> float:
        """Discount amount for ``order_amount`` (never more than the total)."""
        amount = float(order_amount or 0)
        value = float(self.discount_value or 0)
        if self.discount_type == "percentage":
            discount = amount * value / 100.0
            max_discount = float(self.max_discount_amount or 0)
            if max_discount:
                discount = min(discount, max_discount)
        else:
            discount = value
        return round(min(discount, amount), 2)

    def apply(self, order_amount):
        """Return ``(final_total, discount)`` for ``order_amount``."""
        amount = float(order_amount or 0)
        discount = self.calculate_discount(amount)
        return round(amount - discount, 2), discount

    def is_valid(self, order_amount=None, user=None):
        """Return ``(is_valid, reason)`` for the given order/user."""
        if not self.is_active:
            return False, "This coupon is no longer active."

        now = timezone.now()
        if self.valid_from and now < self.valid_from:
            return False, "This coupon is not valid yet."
        if self.valid_until and now > self.valid_until:
            return False, "This coupon has expired."
        if self.max_uses and (self.times_used or 0) >= self.max_uses:
            return False, "This coupon has reached its usage limit."

        minimum = float(self.minimum_order_amount or 0)
        if order_amount is not None and float(order_amount) < minimum:
            return False, f"Order total is below the minimum of {minimum:.2f}."

        if user is not None and getattr(user, "is_authenticated", False):
            if self.max_uses_per_user:
                used = self.usages.filter(user=user).count()
                if used >= self.max_uses_per_user:
                    return False, "You have already used this coupon."

        return True, ""

    def record_usage(self, user=None, order=None):
        """Record one redemption and bump the aggregate counter."""
        usage = CouponUsage.objects.create(coupon=self, user=user)
        self.times_used = (self.times_used or 0) + 1
        self.save(update_fields=["times_used", "updated_at"])
        return usage


class CouponUsage(AbstractCouponUsage):
    """Concrete LMS per-user coupon usage record."""

    coupon = models.ForeignKey(Coupon, on_delete=models.CASCADE, related_name="usages")
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="coupon_usages"
    )

    class Meta:
        app_label = "shared"
        verbose_name = _("Coupon Usage")
        verbose_name_plural = _("Coupon Usages")
