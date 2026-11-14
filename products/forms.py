from django import forms
from .models import Product


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        exclude = ("user", "watt")

        widgets = {
            "name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter product name",
            }),
            "sku": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Product SKU (optional)",
            }),
            "category": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter category",
            }),
            "unit": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "pcs, kg, litre, box...",
            }),
        }
