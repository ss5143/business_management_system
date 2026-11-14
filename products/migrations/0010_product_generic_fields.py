from django.db import migrations, models


def populate_generic_product_names(apps, schema_editor):
    Product = apps.get_model("products", "Product")
    for product in Product.objects.all().iterator():
        current_name = (product.name or "").strip()
        if not current_name or current_name == "Unnamed Product":
            category = (product.category or "Product").strip()
            legacy_watt = (getattr(product, "watt", "") or "").strip()
            if legacy_watt:
                product.name = f"{category} {legacy_watt}W"
            else:
                product.name = category
            product.save(update_fields=["name"])


class Migration(migrations.Migration):

    dependencies = [
        ("products", "0009_product_user"),
    ]

    operations = [
        migrations.AddField(
            model_name="product",
            name="name",
            field=models.CharField(default="Unnamed Product", max_length=200),
        ),
        migrations.AddField(
            model_name="product",
            name="sku",
            field=models.CharField(blank=True, default="", max_length=100),
        ),
        migrations.AddField(
            model_name="product",
            name="unit",
            field=models.CharField(default="pcs", max_length=30),
        ),
        migrations.RunPython(
            populate_generic_product_names,
            migrations.RunPython.noop,
        ),
        migrations.AlterField(
            model_name="product",
            name="category",
            field=models.CharField(default="General", max_length=100),
        ),
    ]
