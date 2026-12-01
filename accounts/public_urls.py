from django.urls import path
from . import public_views

urlpatterns = [
    path("guides/warehouse-management/", public_views.warehouse_article, name="warehouse_article"),
    path("guides/inventory-control/", public_views.inventory_control_article, name="inventory_control_article"),
    path("guides/inventory-management/", public_views.inventory_article, name="inventory_article"),
    path("guides/stock-management/", public_views.stock_article, name="stock_article"),
    path("about/", public_views.about_us, name="about_us"),
    path("privacy-policy/", public_views.privacy_policy, name="privacy_policy"),
    path("terms-and-conditions/", public_views.terms_conditions, name="terms_conditions"),
    path("contact/", public_views.contact_us, name="contact_us"),
]
