from django.contrib.sitemaps import Sitemap
from django.urls import reverse


class PublicPagesSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.7

    def items(self):
        return [
            "public_home",
            "about_us",
            "contact_us",
            "privacy_policy",
            "terms_conditions",
            "inventory_article",
            "stock_article",
            "inventory_control_article",
            "warehouse_article",
        ]

    def location(self, item):
        return reverse(item)
