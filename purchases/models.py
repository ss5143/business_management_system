
from django.conf import settings
from django.db import models


class Purchase(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="purchase_records",
    )

    supplier = models.CharField(max_length=100)

    # Optional legacy link: retained for old purchase records.


    # Manually entered product name for new purchases.
    product_name = models.CharField(max_length=150, blank=True, default="")

    # Legacy columns retained for existing database compatibility.
    product_type = models.CharField(max_length=50, default="General")
    watt = models.PositiveIntegerField(default=0)

    quantity = models.PositiveIntegerField()
    purchase_price = models.DecimalField(max_digits=10, decimal_places=2)
    date = models.DateTimeField(auto_now_add=True)
    @property
    def total_amount(self):
        return self.quantity * self.purchase_price
    def __str__(self):
       return f"{self.product_name} - {self.quantity}"