from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("purchases", "0003_purchase_user"),
    ]

    operations = [
        migrations.AlterField(
            model_name="purchase",
            name="product_type",
            field=models.CharField(default="General", max_length=50),
        ),
        migrations.AlterField(
            model_name="purchase",
            name="watt",
            field=models.PositiveIntegerField(default=0),
        ),
    ]
