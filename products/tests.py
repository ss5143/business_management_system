from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from orders.models import Order, OrderItem
from purchases.models import Purchase

from .models import Product


class ProductTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="owner", password="pass-12345"
        )
        self.client.force_login(self.user)
        self.product = Product.objects.create(
            user=self.user, name="Bulb", sale_price=Decimal("80"),
            purchase_price=Decimal("50"), stock=3,
        )

    def test_dashboard_renders_with_purchased_column(self):
        Purchase.objects.create(
            user=self.user, supplier="ABC", product_name="bulb ",
            quantity=7, purchase_price=Decimal("40"),
        )
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        row = response.context["product_sales"][0]
        self.assertEqual(row["purchased"], 7)
        self.assertContains(response, "Low Stock Alert")

    def test_delete_product_with_post(self):
        response = self.client.post(reverse("delete_product", args=[self.product.id]))
        self.assertRedirects(response, reverse("home"))
        self.assertFalse(Product.objects.exists())

    def test_delete_product_get_does_nothing(self):
        self.client.get(reverse("delete_product", args=[self.product.id]))
        self.assertTrue(Product.objects.exists())

    def test_delete_product_used_in_order_shows_message_not_crash(self):
        order = Order.objects.create(user=self.user, customer_name="A")
        OrderItem.objects.create(order=order, product=self.product, quantity=1, unit_price=Decimal("80"))
        response = self.client.post(reverse("delete_product", args=[self.product.id]), follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Product.objects.exists())
        self.assertContains(response, "cannot be deleted")

    def test_add_edit_detail_export(self):
        for url in [
            reverse("add_product"),
            reverse("edit_product", args=[self.product.id]),
            reverse("product_detail", args=[self.product.id]),
            reverse("export_products_excel"),
        ]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_add_product(self):
        response = self.client.post(reverse("add_product"), {
            "name": "Fan", "sku": "", "category": "General", "unit": "pcs",
            "purchase_price": "10", "sale_price": "15", "stock": "4",
        })
        self.assertRedirects(response, reverse("home"))
        self.assertTrue(Product.objects.filter(name="Fan", user=self.user).exists())
