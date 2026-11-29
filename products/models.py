
from django.conf import settings
from django.db import models


class Product(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="product_records"
    )

    name = models.CharField(max_length=200, default="Unnamed Product")
    sku = models.CharField(max_length=100, blank=True)
    category = models.CharField(max_length=100, default="General")

    unit = models.CharField(max_length=30, default="pcs")

    purchase_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )
    sale_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    stock = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)
    deletion_reason = models.TextField(blank=True, default="")
    is_deleted = models.BooleanField(default=False)
    image = models.ImageField(upload_to="products/", blank=True, null=True)

    # Temporary legacy field: old records and code compatibility
    watt = models.CharField(max_length=20, blank=True, default="")

    def __str__(self):
        return self.name
