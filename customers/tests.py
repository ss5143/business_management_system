from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from company.models import Company
from suppliers.models import Supplier

from .models import Customer


class PeopleAndCompanyTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(username="owner", password="pass-12345")
        self.client.force_login(self.user)

    def test_customer_add_list_delete(self):
        self.client.post(reverse("add_customer"), {"name": "Sara", "phone": "0300", "address": "Dina"})
        customer = Customer.objects.get(user=self.user)
        response = self.client.get(reverse("customer_list"))
        self.assertContains(response, "Sara")
        self.assertContains(response, "app-shell")
        self.client.post(reverse("delete_customer", args=[customer.id]))
        self.assertFalse(Customer.objects.exists())

    def test_supplier_add_list_delete(self):
        self.client.post(reverse("add_supplier"), {"name": "ABC", "phone": "0300", "address": "Lahore"})
        supplier = Supplier.objects.get(user=self.user)
        self.assertContains(self.client.get(reverse("supplier_list")), "ABC")
        self.assertEqual(self.client.get(reverse("add_supplier")).status_code, 200)
        self.client.post(reverse("delete_supplier", args=[supplier.id]))
        self.assertFalse(Supplier.objects.exists())

    def test_company_settings_and_safe_next(self):
        response = self.client.get(reverse("edit_company") + "?next=javascript:alert(1)")
        self.assertEqual(response.status_code, 200)
        self.assertNotContains(response, "javascript:alert")
        response = self.client.post(reverse("edit_company"), {
            "name": "Saad Traders", "phone": "1", "address": "Dina", "next": "/orders/",
        })
        self.assertRedirects(response, "/orders/", fetch_redirect_response=False)
        self.assertEqual(Company.objects.get(user=self.user).name, "Saad Traders")
        self.assertContains(self.client.get(reverse("customer_list")), "Saad Traders")

    def test_company_logo_must_be_image(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        bad = SimpleUploadedFile("logo.png", b"not an image", content_type="image/png")
        response = self.client.post(reverse("edit_company"), {
            "name": "X", "phone": "1", "address": "Y", "logo": bad,
        })
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Company.objects.filter(user=self.user, name="X").exists())

    def test_reports_and_purchase_pages(self):
        self.assertEqual(self.client.get(reverse("reports")).status_code, 200)
        self.assertEqual(self.client.get(reverse("add_purchase")).status_code, 200)
        response = self.client.post(reverse("add_purchase"), {
            "supplier": "ABC", "product_name": "Bulb", "quantity": "3", "purchase_price": "40",
        })
        self.assertRedirects(response, reverse("home"))
