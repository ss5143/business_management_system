from django.contrib import admin
from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "sku",
        "category",
        "unit",
        "purchase_price",
        "sale_price",
        "stock",
        "user",
    )
    list_filter = ("category", "unit")
    search_fields = ("name", "sku", "category")
