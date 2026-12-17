"""Cart & checkout endpoints — reconstructed from ``apps.core.urls`` wiring.

The original view modules are missing (``views/`` was an empty package); the
classes below implement the routes registered under the ``cart`` namespace
(``/cart/count|items|subtotal|update|remove|add|checkout``) on top of the
reconstructed ``CartService``.
"""

from __future__ import annotations

import logging

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views import View

from apps.pages.products.services.cart_service import CartService

logger = logging.getLogger(__name__)


def _json(data, status: int = 200) -> JsonResponse:
    return JsonResponse(data, status=status)


class CartCountView(View):
    """GET /cart/count/ → {"count": N}."""

    def get(self, request: HttpRequest) -> HttpResponse:
        return _json({"count": CartService.get_cart_count(request)})


class CartView(View):
    """GET /cart/items/ → cart line items for HTMX/drawer consumption."""

    def get(self, request: HttpRequest) -> HttpResponse:
        cart = CartService.get_or_create_cart(request)
        items = [
            {
                "id": str(item.pk),
                "product_id": item.product_id,
                "product_name": item.product_name,
                "price": str(item.price),
                "quantity": item.quantity,
                "total_price": str(item.total_price),
            }
            for item in cart.items.all()
        ]
        if request.headers.get("HX-Request") == "true":
            return render(
                request, "products/products/cart/items_fragment.html",
                {"cart": cart, "items": items},
            )
        return _json({"items": items, "count": cart.total_items, "total": str(cart.total_price)})


class CartSubtotalView(View):
    """GET /cart/subtotal/ → {"subtotal": "...", "count": N}."""

    def get(self, request: HttpRequest) -> HttpResponse:
        cart = CartService.get_or_create_cart(request)
        return _json({"subtotal": str(cart.total_price), "count": cart.total_items})


class CartUpdateQuantityView(View):
    """POST /cart/update/<item_id>/ → updates quantity for a line item."""

    def post(self, request: HttpRequest, item_id: str) -> HttpResponse:
        cart = CartService.get_or_create_cart(request)
        try:
            quantity = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError):
            quantity = 1
        item = CartService.update_quantity(cart, item_id, quantity)
        if item is None:
            return _json({"removed": True, "count": cart.total_items}, status=200)
        return _json(
            {"quantity": item.quantity, "total_price": str(item.total_price),
             "count": cart.total_items}
        )


class CartRemoveItemView(View):
    """POST /cart/remove/<item_id>/ → removes a line item."""

    def post(self, request: HttpRequest, item_id: str) -> HttpResponse:
        cart = CartService.get_or_create_cart(request)
        removed = CartService.remove_item(cart, item_id)
        return _json({"removed": removed, "count": CartService.get_cart_count(request)})


class CartAddItemView(View):
    """POST /cart/add/ → adds a product (product_id + optional quantity)."""

    def post(self, request: HttpRequest) -> HttpResponse:
        product_id = request.POST.get("product_id")
        if not product_id:
            return _json({"error": "product_id is required"}, status=400)
        try:
            quantity = max(1, int(request.POST.get("quantity", 1)))
        except (TypeError, ValueError):
            quantity = 1

        product = _resolve_product(product_id)
        cart = CartService.get_or_create_cart(request)
        CartService.add_item(cart, product, quantity)
        return _json({"added": True, "count": CartService.get_cart_count(request)})


class CheckoutView(View):
    """GET/POST /cart/checkout/ → checkout page for the current cart."""

    def get(self, request: HttpRequest) -> HttpResponse:
        cart = CartService.get_or_create_cart(request)
        if not cart.items.exists():
            return redirect("cart:cart-items")
        return render(request, "products/products/checkout.html", {"cart": cart})

    def post(self, request: HttpRequest) -> HttpResponse:
        # Payment orchestration lives in the (missing) checkout service.
        return _json({"error": "checkout is not available"}, status=501)


def _resolve_product(product_id: str):
    """Best-effort product resolution across the product catalogs.

    Course lookup is removed with the LMS; products are now resolved only from
    the apps.products catalog. Unknown identifiers fall back to a stub so the
    cart UI does not 500 on stale product links.
    """
    try:
        from apps.products.models import Product

        return Product.objects.filter(pk=product_id).first()
    except Exception:  # pragma: no cover
        pass

    class _FallbackProduct:
        """Denormalised stub for unknown product identifiers."""

        pk = product_id
        title = str(product_id)
        short_description = ""
        price = 0

    return _FallbackProduct()
