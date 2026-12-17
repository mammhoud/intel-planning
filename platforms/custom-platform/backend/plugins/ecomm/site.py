"""Ecomm plugin routing — django-fusion ``Application`` + ``ModelViewset``.

Routes (mounted under ``/components/ecomm/``)::

    /components/ecomm/                  cart page
    /components/ecomm/add/<product_id>/  POST add a product to the cart
    /components/ecomm/add-course/<course_id>/  POST add a course to the cart
    /components/ecomm/update/<product_id>/      POST mutate a product line
    /components/ecomm/update-course/<course_id>/ POST mutate a course line
    /components/ecomm/count/            HTMX cart badge fragment
    /components/ecomm/checkout/         POST capture Order(pending)
    /components/ecomm/orders/<pk>/      order confirmation
    /components/ecomm/order/…           OrderViewset (fulfilment queue)
"""

from __future__ import annotations

from django.urls import path
from django.utils.translation import gettext_lazy as _
from django_fusion.routes.core.base import menu_path
from django_fusion.routes.core.sites import Application, Module
from django_fusion.routes.models.crud import ModelViewset

from core.permissions import can

from . import views
from .models import Order

__all__ = ["Application", "Module", "OrderViewset", "ecomm_application", "ecomm_module"]


class OrderViewset(ModelViewset):
    """Fulfilment queue — every captured order, moderator/editor gated."""

    icon = "receipt_long"
    model = Order

    list_columns = ("id", "email", "status", "total", "created_at")
    list_filter_fields = ("status",)
    list_ordering_fields = ("created_at",)

    def has_view_permission(self, user, obj=None):
        if obj is not None:
            owner_ok = obj.user_id is not None and obj.user_id == getattr(user, "pk", None)
            if owner_ok:
                return True
        return can(user, "order.view")

    def has_add_permission(self, user):
        return False  # orders are created by checkout only

    def has_change_permission(self, user, obj=None):
        return can(user, "order.fulfill")

    def has_delete_permission(self, user, obj=None):
        return False  # financial records are cancelled, never deleted


class EcommApplication(Application):
    """Cart + checkout routes with menu metadata."""

    title = "Shop"
    icon = "shopping_cart"
    app_name = "ecomm"
    viewsets = [OrderViewset()]

    urlpatterns = [
        menu_path("", views.cart_detail, name="cart", icon="shopping_cart", title="Cart"),
        path("add/<int:product_id>/", views.add_to_cart, name="add"),
        path(
            "add-course/<int:course_id>/",
            views.add_course_to_cart,
            name="add_course",
        ),
        path("update/<int:product_id>/", views.update_cart_item, name="update"),
        path(
            "update-course/<int:course_id>/",
            views.update_course_item,
            name="update_course",
        ),
        path("count/", views.cart_count, name="count"),
        menu_path("checkout/", views.checkout, name="checkout", icon="credit_card", title="Checkout"),
        path("orders/", views.order_list, name="orders"),
        path("orders/<int:pk>/", views.order_detail, name="order"),
    ]


ecomm_application = EcommApplication()

ecomm_module = Module(title=_("Shop"), icon="shopping_cart", viewsets=[ecomm_application])
