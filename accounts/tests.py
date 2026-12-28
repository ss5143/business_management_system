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


class PublicPagesTests(TestCase):

    PAGES = [
        "/", "/about/", "/contact/", "/privacy-policy/", "/terms-and-conditions/",
        "/guides/inventory-management/", "/guides/stock-management/",
        "/guides/inventory-control/", "/guides/warehouse-management/",
    ]

    def test_public_pages_render_with_seo_tags(self):
        for url in self.PAGES:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                html = response.content.decode()
                self.assertEqual(html.count("<title>"), 1)
                self.assertEqual(html.count("<h1"), 1)
                self.assertIn('<link rel="canonical"', html)
                self.assertIn('name="description"', html)
                self.assertIn('property="og:title"', html)
                self.assertIn("public.css", html)

    def test_home_keeps_verification_and_adsense(self):
        html = self.client.get("/").content.decode()
        self.assertIn("google-site-verification", html)
        self.assertIn("pagead2.googlesyndication.com", html)
        self.assertIn("ERP Login", html)

    def test_logged_in_visitor_sees_dashboard_button(self):
        get_user_model().objects.create_user(username="u2", password="pass-12345")
        self.client.login(username="u2", password="pass-12345")
        self.assertContains(self.client.get("/"), "Open Dashboard")

    def test_robots_sitemap_ads(self):
        self.assertContains(self.client.get("/robots.txt"), "Sitemap:")
        self.assertContains(self.client.get("/sitemap.xml"), "/guides/stock-management/")
        self.assertEqual(self.client.get("/ads.txt").status_code, 200)
