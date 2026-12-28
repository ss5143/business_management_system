from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class LoginTests(TestCase):

    def setUp(self):
        get_user_model().objects.create_user(username="owner", password="pass-12345")

    def test_login_page(self):
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)
        self.assertEqual(self.client.get(reverse("account_signup")).status_code, 200)

    def test_empty_fields_show_error_on_same_page(self):
        response = self.client.post(reverse("login"), {"username": "", "password": ""})
        self.assertContains(response, "Username and Password are required.")

    def test_wrong_password(self):
        response = self.client.post(reverse("login"), {"username": "owner", "password": "bad"})
        self.assertContains(response, "Invalid Username or Password")

    def test_next_is_followed_only_on_same_site(self):
        response = self.client.post(
            reverse("login"),
            {"username": "owner", "password": "pass-12345", "next": "/reports/"},
        )
        self.assertRedirects(response, "/reports/")
        self.client.logout()
        response = self.client.post(
            reverse("login"),
            {"username": "owner", "password": "pass-12345", "next": "https://evil.example/"},
        )
        self.assertRedirects(response, reverse("home"))

    def test_logout_post(self):
        self.client.login(username="owner", password="pass-12345")
        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("login"))

    def test_dashboard_needs_login(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 302)
