"""Ecomm cart/order regression tests.

These cover the controls the storefront now renders: quantity changes and
removal over HTMX, order history for owners and guest sessions, and the
owner/staff boundary on order receipts.
"""

from __future__ import annotations

import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.content.models.products import Product
from plugins.ecomm.models import Cart, Order

User = get_user_model()


class EcommCartOrderTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="buyer",
            email="buyer@example.com",
            password="pw-123456",
        )
        self.other = User.objects.create_user(
            username="other",
            email="other@example.com",
            password="pw-123456",
        )
        self.product = Product.objects.create(
            title="Cart test product",
            slug="cart-test-product",
            short_description="A row for cart tests.",
            price="12.50",
            currency="USD",
            is_published=True,
        )
        self.client.force_login(self.user)
        self.client.get("/components/ecomm/")  # create session/cart
        self.cart = Cart.objects.get(user=self.user)

    def _add(self, quantity=1):
        self.cart.items.update_or_create(
            product=self.product, defaults={"quantity": quantity}
        )

    def test_increment_decrement_and_remove_update_the_region(self):
        self._add(1)
        inc = self.client.post(
            f"/components/ecomm/update/{self.product.pk}/",
            {"action": "increment"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(inc.status_code, 200)
        self.assertContains(inc, "data-cart-line")
        self.assertEqual(self.cart.items.get(product=self.product).quantity, 2)
        trigger = json.loads(inc["HX-Trigger"])
        self.assertEqual(trigger["fusion:cart-changed"]["count"], 2)

        dec = self.client.post(
            f"/components/ecomm/update/{self.product.pk}/",
            {"action": "decrement"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(dec.status_code, 200)
        self.assertEqual(self.cart.items.get(product=self.product).quantity, 1)

        remove = self.client.post(
            f"/components/ecomm/update/{self.product.pk}/",
            {"action": "remove"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(remove.status_code, 200)
        self.assertFalse(self.cart.items.filter(product=self.product).exists())
        self.assertContains(remove, "Your cart is empty")

    def test_set_zero_removes_the_line(self):
        self._add(3)
        response = self.client.post(
            f"/components/ecomm/update/{self.product.pk}/",
            {"action": "set", "quantity": "0"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(self.cart.items.filter(product=self.product).exists())

    def test_cart_totals_use_line_quantity(self):
        self._add(3)
        response = self.client.get("/components/ecomm/")
        self.assertContains(response, "37.50")

    def test_order_history_is_scoped_to_the_user(self):
        mine = Order.objects.create(user=self.user, email=self.user.email, total="12.50")
        Order.objects.create(user=self.other, email=self.other.email, total="99.00")
        response = self.client.get("/components/ecomm/orders/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, f"/components/ecomm/orders/{mine.pk}/")
        self.assertNotContains(response, "99.00")

    def test_order_receipt_rejects_another_users_pending_order(self):
        order = Order.objects.create(user=self.other, email=self.other.email, total="12.50")
        response = self.client.get(f"/components/ecomm/orders/{order.pk}/")
        self.assertEqual(response.status_code, 404)

    def test_owner_and_staff_can_open_an_order(self):
        order = Order.objects.create(user=self.user, email=self.user.email, total="12.50")
        self.assertEqual(self.client.get(f"/components/ecomm/orders/{order.pk}/").status_code, 200)

        self.client.force_login(self.other)
        self.other.is_staff = True
        self.other.save(update_fields=["is_staff"])
        self.assertEqual(self.client.get(f"/components/ecomm/orders/{order.pk}/").status_code, 200)

    def test_guest_receipt_is_scoped_to_the_checkout_session(self):
        order = Order.objects.create(user=None, email="guest@example.com", total="12.50")
        self.client.logout()
        denied = self.client.get(f"/components/ecomm/orders/{order.pk}/")
        self.assertEqual(denied.status_code, 404)

        session = self.client.session
        session["ecomm_order_ids"] = [order.pk]
        session.save()
        allowed = self.client.get(f"/components/ecomm/orders/{order.pk}/")
        self.assertEqual(allowed.status_code, 200)

    def test_html_checkout_remembers_the_order_for_the_guest(self):
        self.client.logout()
        self.client.post(
            f"/components/ecomm/add/{self.product.pk}/",
            {"quantity": 2, "next": "/components/ecomm/"},
        )
        response = self.client.post(
            "/components/ecomm/checkout/",
            {"email": "guest@example.com"},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get(email="guest@example.com")
        self.assertIn(order.pk, self.client.session["ecomm_order_ids"])
        self.assertContains(response, f"Order #{order.pk}")

    # ── JSON cart contract ─────────────────────────────────────────────────

    def _cart_post(self, **payload):
        return self.client.post(
            "/apis/ecomm/cart/",
            data=json.dumps(payload),
            content_type="application/json",
        )

    def test_json_cart_mutations_match_the_persisted_cart(self):
        response = self._cart_post(action="add", product_id=self.product.pk, quantity=2)
        self.assertEqual(response.status_code, 200)
        payload = response.json()["cart"]
        self.assertEqual(payload["count"], 2)
        self.assertEqual(payload["total"], "25.00")
        self.assertEqual(payload["currency"], "USD")
        self.assertEqual(payload["lines"][0]["line_total"], "25.00")
        self.assertEqual(payload["lines"][0]["quantity"], 2)

        response = self._cart_post(action="set", product_id=self.product.pk, quantity=3)
        self.assertEqual(response.json()["cart"]["total"], "37.50")
        self.assertEqual(self.cart.items.get(product=self.product).quantity, 3)

        response = self._cart_post(action="remove", product_id=self.product.pk)
        self.assertEqual(response.json()["cart"]["count"], 0)
        self.assertEqual(response.json()["cart"]["total"], "0.00")
        self.assertFalse(self.cart.items.exists())

    def test_guest_json_cart_merges_into_the_user_cart_on_login(self):
        self.client.logout()
        response = self._cart_post(action="add", product_id=self.product.pk, quantity=2)
        self.assertEqual(response.status_code, 200)
        session_cart = Cart.objects.get(session_key=response.wsgi_request.session.session_key)
        self.assertEqual(session_cart.count(), 2)

        self.assertTrue(self.client.login(username="buyer", password="pw-123456"))
        self.cart.refresh_from_db()
        self.assertEqual(self.cart.count(), 2)
        self.assertFalse(Cart.objects.filter(pk=session_cart.pk).exists())

        state = self.client.get("/apis/shop/").json()["cart"]
        self.assertEqual(state["count"], 2)
        self.assertEqual(state["total"], "25.00")

    # ── Course lines (learning catalog shares the storefront cart) ────────

    def _course(self):
        from plugins.learning.models import Course

        return Course.objects.create(
            title="Cart test course",
            slug="cart-test-course",
            instructor=self.user,
            price="49.00",
            is_published=True,
        )

    def test_json_cart_accepts_a_course_line(self):
        course = self._course()
        response = self._cart_post(action="add", course_id=course.pk, quantity=2)
        self.assertEqual(response.status_code, 200)
        payload = response.json()["cart"]
        self.assertEqual(payload["count"], 2)
        self.assertEqual(payload["total"], "98.00")
        self.assertEqual(payload["currency"], "USD")
        line = payload["lines"][0]
        self.assertEqual(line["course_id"], course.pk)
        self.assertNotIn("product_id", line)
        self.assertEqual(line["quantity"], 2)

        updated = self._cart_post(action="set", course_id=course.pk, quantity=1)
        self.assertEqual(updated.json()["cart"]["total"], "49.00")

        removed = self._cart_post(action="remove", course_id=course.pk)
        self.assertEqual(removed.json()["cart"]["count"], 0)
        self.assertFalse(self.cart.items.exists())

    def test_html_course_add_and_update_route(self):
        course = self._course()
        added = self.client.post(f"/components/ecomm/add-course/{course.pk}/", {"quantity": 1})
        self.assertEqual(added.status_code, 302)
        self.assertEqual(self.cart.items.get(course=course).quantity, 1)

        page = self.client.get("/components/ecomm/")
        self.assertContains(page, course.title)
        self.assertContains(page, f"/components/ecomm/update-course/{course.pk}/")

        inc = self.client.post(
            f"/components/ecomm/update-course/{course.pk}/",
            {"action": "increment"},
            HTTP_HX_REQUEST="true",
        )
        self.assertEqual(inc.status_code, 200)
        self.assertEqual(self.cart.items.get(course=course).quantity, 2)
        self.assertContains(inc, course.title)

    def test_course_line_checkout_captures_a_course_order_item(self):
        course = self._course()
        self._cart_post(action="add", course_id=course.pk, quantity=1)
        response = self.client.post(
            "/apis/ecomm/checkout/",
            data=json.dumps({"email": self.user.email}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get(pk=response.json()["order"]["id"])
        self.assertEqual(order.total, Decimal("49.00"))
        line = order.items.get()
        self.assertEqual(line.course, course)
        self.assertIsNone(line.product_id)
        self.assertFalse(self.cart.items.exists())

        from django.core import mail

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(course.title, mail.outbox[0].body)

    # ── Checkout, payment, receipt, email ─────────────────────────────────

    def test_json_checkout_captures_paid_order_and_clears_cart(self):
        self._cart_post(action="add", product_id=self.product.pk, quantity=2)
        response = self.client.post(
            "/apis/ecomm/checkout/",
            data=json.dumps({"email": self.user.email}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        body = response.json()
        order = Order.objects.get(pk=body["order"]["id"])
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.email, self.user.email)
        self.assertEqual(order.total, Decimal(self.product.price) * 2)
        self.assertEqual(order.status, Order.PAID)
        self.assertEqual(order.payment_provider, "mock")
        self.assertTrue(order.payment_reference.startswith("mock_"))
        self.assertEqual(order.items.count(), 1)
        line = order.items.get()
        self.assertEqual(line.quantity, 2)
        self.assertEqual(line.unit_price, Decimal(self.product.price))
        self.assertEqual(line.line_total, Decimal(self.product.price) * 2)
        self.assertEqual(body["cart"]["count"], 0)
        self.assertFalse(self.cart.items.exists())

        from django.core import mail

        self.assertEqual(len(mail.outbox), 1)
        self.assertIn(f"Order #{order.pk}", mail.outbox[0].subject)
        self.assertEqual(mail.outbox[0].to, [self.user.email])
        self.assertIn("Payment received.", mail.outbox[0].body)
        self.assertIn(self.product.title, mail.outbox[0].body)

        history = self.client.get("/components/ecomm/orders/")
        self.assertContains(history, f"/components/ecomm/orders/{order.pk}/")
        self.assertContains(history, "Paid")
        receipt = self.client.get(f"/components/ecomm/orders/{order.pk}/")
        self.assertContains(receipt, f"Order #{order.pk}")
        self.assertContains(receipt, "Payment received")
        self.assertContains(receipt, "Payment reference")
        self.assertContains(receipt, "25.00")

    def test_html_checkout_uses_the_same_payment_and_email_contract(self):
        self._add(2)
        response = self.client.post(
            "/components/ecomm/checkout/",
            {"email": self.user.email},
            follow=True,
        )
        self.assertEqual(response.status_code, 200)
        order = Order.objects.get(user=self.user)
        self.assertEqual(order.status, Order.PAID)
        self.assertEqual(order.total, Decimal("25.00"))
        self.assertEqual(order.items.get().quantity, 2)
        self.assertFalse(self.cart.items.exists())
        self.assertContains(response, "Payment received")

        from django.core import mail

        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, [self.user.email])

    # ── Role-gated fulfilment CRUD ────────────────────────────────────────

    def test_order_queue_denies_a_member_and_allows_an_editor(self):
        order = Order.objects.create(user=self.other, email=self.other.email, total="12.50")
        denied = self.client.get("/components/ecomm/order/")
        self.assertEqual(denied.status_code, 403)
        denied_change = self.client.get(f"/components/ecomm/order/{order.pk}/change/")
        self.assertEqual(denied_change.status_code, 403)

        from django.contrib.auth.models import Group

        self.user.groups.add(Group.objects.get_or_create(name="Editor Group")[0])
        allowed = self.client.get("/components/ecomm/order/")
        self.assertEqual(allowed.status_code, 200)

    def test_editor_can_open_the_order_change_page(self):
        from django.contrib.auth.models import Group

        order = Order.objects.create(user=self.other, email=self.other.email, total="12.50")
        self.user.groups.add(Group.objects.get_or_create(name="Editor Group")[0])
        response = self.client.get(f"/components/ecomm/order/{order.pk}/change/")
        self.assertEqual(response.status_code, 200)
