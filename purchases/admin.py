from django.contrib import admin
from .models import Purchase


@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = (
        "product_name",
        "supplier",
        "quantity",
        "purchase_price",
        "date",
        "user",
    )

    list_filter = ("date",)

    search_fields = ("product_name", "supplier")