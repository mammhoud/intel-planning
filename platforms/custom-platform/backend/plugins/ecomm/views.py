"""Ecomm views — cart mutations, count fragment, checkout capture."""

from __future__ import annotations

import json

from django.contrib import messages
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.events.payments import PaymentGatewayError

from .models import Cart, Order
from .services import capture_order_from_cart, notify_order_confirmation, remember_order

# Fixed aggregate contract — see core.catalogue + root URL conf.
ECOMM_BASE = "/components/ecomm/"

__all__ = [
    "add_course_to_cart",
    "add_to_cart",
    "cart_count",
    "cart_detail",
    "checkout",
    "order_detail",
    "order_list",
    "update_cart_item",
    "update_course_item",
]


def _product_or_404(request, product_id: int):
    from apps.content.models.products import Product

    return get_object_or_404(Product, pk=product_id, is_published=True)


def _course_or_404(request, course_id: int):
    from plugins.learning.models import Course

    return get_object_or_404(Course, pk=course_id, is_published=True)


def _line_lookup(product=None, course=None) -> dict:
    """Cart-line key for a product-backed or course-backed line."""
    return {"course": course} if course is not None else {"product": product}


def _add_line(request, *, product=None, course=None):
    quantity = max(1, int(request.POST.get("quantity") or 1))
    cart = Cart.for_request(request)
    item, created = cart.items.get_or_create(**_line_lookup(product, course))
    if not created:
        item.quantity += quantity
    item.save(update_fields=["quantity"])
    messages.success(request, f"“{item.title}” added to your cart.")
    next_url = request.POST.get("next") or ECOMM_BASE
    return redirect(next_url)


@require_POST
def add_to_cart(request, product_id: int):
    return _add_line(request, product=_product_or_404(request, product_id))


@require_POST
def add_course_to_cart(request, course_id: int):
    return _add_line(request, course=_course_or_404(request, course_id))


def cart_count(request):
    """HTMX fragment — the header cart badge (works for anon sessions)."""
    try:
        count = Cart.for_request(request).count()
    except Exception:
        count = 0
    return render(request, "ecomm/cart_count.html", {"cart_count": count})


def _cart_context(request):
    cart = Cart.for_request(request)
    return {"cart": cart, "items": cart.items.select_related("product", "course")}


def cart_detail(request):
    return render(request, "ecomm/cart.html", _cart_context(request))


@require_POST
def update_cart_item(request, product_id: int):
    """HTMX cart mutation for a product line: decrement/increment/remove/set."""
    return _update_line(request, product=_product_or_404(request, product_id))


@require_POST
def update_course_item(request, course_id: int):
    """HTMX cart mutation for a course line: decrement/increment/remove/set."""
    return _update_line(request, course=_course_or_404(request, course_id))


def _update_line(request, *, product=None, course=None):
    cart = Cart.for_request(request)
    item = cart.items.filter(**_line_lookup(product, course)).first()
    action = (request.POST.get("action") or "set").lower()

    if item is not None:
        if action == "remove":
            item.delete()
        elif action == "increment":
            item.quantity += 1
            item.save(update_fields=["quantity"])
        elif action == "decrement":
            item.quantity -= 1
            if item.quantity <= 0:
                item.delete()
            else:
                item.save(update_fields=["quantity"])
        else:
            try:
                quantity = int(request.POST.get("quantity") or 0)
            except (TypeError, ValueError):
                quantity = 0
            if quantity <= 0:
                item.delete()
            else:
                item.quantity = quantity
                item.save(update_fields=["quantity"])

    context = _cart_context(request)
    if (request.headers.get("HX-Request") or "").lower() == "true":
        response = render(request, "ecomm/partials/cart_contents.html", context)
        response["HX-Trigger"] = json.dumps(
            {"fusion:cart-changed": {"count": context["cart"].count()}}
        )
        return response

    messages.success(request, "Cart updated.")
    return redirect(ECOMM_BASE)


def order_list(request):
    """Order history for the signed-in owner or the guest checkout session."""
    user = getattr(request, "user", None)
    ids = list(getattr(request.session, "get", lambda *a, **k: [])("ecomm_order_ids", []))
    base = Order.objects.all()
    if user is not None and user.is_authenticated:
        orders = base.filter(Q(user=user) | Q(pk__in=ids))
    else:
        orders = base.filter(pk__in=ids)
    orders = (
        orders.distinct()
        .prefetch_related("items__product", "items__course")
        .order_by("-created_at")
    )
    return render(request, "ecomm/order_list.html", {"orders": orders})


@require_POST
def checkout(request):
    """Capture the cart, take payment (mock by default), and email a receipt."""
    cart = Cart.for_request(request)
    items = list(cart.items.select_related("product", "course"))
    if not items:
        messages.info(request, "Your cart is empty.")
        return redirect(ECOMM_BASE)

    user = getattr(request, "user", None)
    try:
        order = capture_order_from_cart(
            cart,
            user=user,
            email=(request.POST.get("email") or getattr(user, "email", "") or ""),
        )
    except PaymentGatewayError:
        messages.error(
            request,
            "We could not take payment for this order. Nothing was charged; please try again.",
        )
        return redirect(ECOMM_BASE)
    remember_order(request, order)
    notify_order_confirmation(order)
    payment_copy = "payment received" if order.status == Order.PAID else "pending payment"
    messages.success(request, f"Order #{order.pk} captured — {payment_copy}.")
    return redirect(f"{ECOMM_BASE}orders/{order.pk}/")


def order_detail(request, pk: int):
    order = get_object_or_404(
        Order.objects.prefetch_related("items__product", "items__course"), pk=pk
    )
    user = getattr(request, "user", None)
    session_ids = getattr(request.session, "get", lambda *a, **k: [])(
        "ecomm_order_ids", []
    )
    allowed = (
        (user is not None and user.is_authenticated and order.user_id == user.pk)
        or (user is not None and user.is_staff)
        or order.pk in session_ids
    )
    if not allowed:
        return HttpResponse("Not found.", status=404)
    return render(request, "ecomm/order_detail.html", {"order": order})
