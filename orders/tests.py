from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from customers.models import Customer
from products.models import Product

from .models import Order, OrderItem, Payment


class OrderFlowTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="owner", password="pass-12345"
        )
        self.client.force_login(self.user)
        self.product = Product.objects.create(
            user=self.user,
            name="Bulb",
            unit="pcs",
            purchase_price=Decimal("50"),
            sale_price=Decimal("80"),
            stock=20,
        )

    def make_order(self, qty=5, price="80"):
        return self.client.post(reverse("orders:add_order"), {
            "customer_id": "",
            "walkin_customer_name": "Ali",
            f"quantity_{self.product.id}": str(qty),
            f"sale_price_{self.product.id}": price,
        })

    def test_add_order_reduces_stock_and_saves_profit(self):
        response = self.make_order()
        self.assertRedirects(response, reverse("orders:orders"))
        order = Order.objects.get()
        self.assertEqual(order.total_price, Decimal("400"))
        self.assertEqual(order.customer_name, "Ali")
        self.assertEqual(OrderItem.objects.get().profit, Decimal("150"))
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 15)

    def test_add_order_over_stock_is_rejected(self):
        response = self.make_order(qty=99)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Order.objects.count(), 0)
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 20)

    def test_delete_order_with_payment_is_blocked_not_crash(self):
        self.make_order()
        order = Order.objects.get()
        Payment.objects.create(order=order, user=self.user, amount=Decimal("100"))
        response = self.client.post(reverse("orders:delete_order", args=[order.id]))
        self.assertRedirects(response, reverse("orders:orders"))
        self.assertTrue(Order.objects.filter(id=order.id).exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 15)

    def test_delete_order_without_payment_restores_stock(self):
        self.make_order()
        order = Order.objects.get()
        self.client.post(reverse("orders:delete_order", args=[order.id]))
        self.assertFalse(Order.objects.exists())
        self.product.refresh_from_db()
        self.assertEqual(self.product.stock, 20)

    def test_full_payment_marks_order_paid(self):
        self.make_order()
        order = Order.objects.get()
        self.client.post(reverse("orders:add_payment", args=[order.id]), {"amount": "150"})
        order.refresh_from_db()
        self.assertEqual(order.status, "Pending")
        self.client.post(reverse("orders:add_payment", args=[order.id]), {"amount": "250"})
        order.refresh_from_db()
        self.assertEqual(order.status, "Paid")

    def test_payment_above_balance_is_rejected(self):
        self.make_order()
        order = Order.objects.get()
        self.client.post(reverse("orders:add_payment", args=[order.id]), {"amount": "999"})
        self.assertFalse(Payment.objects.exists())

    def test_edit_cannot_drop_total_below_received(self):
        self.make_order()
        order = Order.objects.get()
        item = OrderItem.objects.get()
        Payment.objects.create(order=order, user=self.user, amount=Decimal("300"))
        self.client.post(reverse("orders:edit_order", args=[order.id]), {
            "update_order": "1",
            f"quantity_{item.id}": "1",
            f"sale_price_{item.id}": "80",
        })
        item.refresh_from_db()
        self.product.refresh_from_db()
        self.assertEqual(item.quantity, 5)
        self.assertEqual(self.product.stock, 15)

    def test_edit_add_product_blank_price_uses_product_price(self):
        self.make_order()
        order = Order.objects.get()
        other = Product.objects.create(
            user=self.user, name="Tube", sale_price=Decimal("120"),
            purchase_price=Decimal("90"), stock=5,
        )
        self.client.post(reverse("orders:edit_order", args=[order.id]), {
            "add_product": "1",
            "product_id": str(other.id),
            "quantity": "2",
            "sale_price": "",
        })
        order.refresh_from_db()
        self.assertEqual(order.total_price, Decimal("640"))

    def test_other_users_order_is_hidden(self):
        self.make_order()
        order = Order.objects.get()
        stranger = get_user_model().objects.create_user(username="x", password="pass-12345")
        self.client.force_login(stranger)
        response = self.client.get(reverse("orders:invoice", args=[order.id]))
        self.assertEqual(response.status_code, 404)

    def test_pages_render(self):
        self.make_order()
        order = Order.objects.get()
        Customer.objects.create(user=self.user, name="Sara", phone="1", address="x")
        for url in [
            reverse("orders:orders"),
            reverse("orders:add_order"),
            reverse("orders:edit_order", args=[order.id]),
            reverse("orders:invoice", args=[order.id]),
            reverse("orders:payment_detail", args=[order.id]),
            reverse("orders:order_detail", args=[order.id]),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_invoice_shows_payment_summary(self):
        self.make_order()
        order = Order.objects.get()
        Payment.objects.create(order=order, user=self.user, amount=Decimal("100"))
        response = self.client.get(reverse("orders:invoice", args=[order.id]))
        self.assertContains(response, "PAYMENT SUMMARY")
        self.assertContains(response, "Rs. 300.00")

    def test_invoice_pdf(self):
        self.make_order()
        order = Order.objects.get()
        response = self.client.get(reverse("orders:invoice_pdf", args=[order.id]))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
