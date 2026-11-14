
from django import forms
from .models import Purchase


class PurchaseForm(forms.ModelForm):
    class Meta:
        model = Purchase
        fields = (
            "supplier",
            "product_name",
            "quantity",
            "purchase_price",
        )
        labels = {
            "supplier": "Supplier Name",
            "product_name": "Product Name",
            "quantity": "Quantity",
            "purchase_price": "Purchase Price",
        }
        widgets = {
            "product_name": forms.TextInput(attrs={
                "placeholder": "Enter product name"
            }),
            "quantity": forms.NumberInput(attrs={
                "min": 1
            }),
            "purchase_price": forms.NumberInput(attrs={
                "step": "0.01",
                "min": "0"
            }),
        }

    def __init__(self, *args, **kwargs):
        kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")
