from pathlib import Path
import shutil
from datetime import datetime

ROOT = Path.cwd()
views_path = ROOT / "orders" / "views.py"
template_path = ROOT / "orders" / "templates" / "add_order.html"

if not views_path.exists() or not template_path.exists():
    raise SystemExit(
        "ERROR: Project root not detected. Open PowerShell in D:\\codes\\led_factory "
        "and run this script there."
    )

stamp = datetime.now().strftime("%Y%m%d_%H%M%S")

views = views_path.read_text(encoding="utf-8")
start = views.find("def add_order(request):")
end = views.find("# ORDERS LIST", start)
if start < 0 or end < 0:
    raise SystemExit("ERROR: add_order section not found; no files changed.")
add_section = views[start:end]

old = '''    products = Product.objects.select_for_update().filter(
        user=request.user
    ).order_by("name")

    if request.method == "POST":'''
new = '''    products = Product.objects.select_for_update().filter(
        user=request.user
    ).order_by("name")

    customers = Customer.objects.filter(
        user=request.user
    ).order_by("name")

    if request.method == "POST":'''
if old not in add_section:
    raise SystemExit("ERROR: Could not find products queryset in add_order; no files changed.")
add_section = add_section.replace(old, new, 1)

old = '''        customer_name = request.POST.get(
            "customer_name",
            "Walk-in Customer"
        ).strip()

        if not customer_name:
            customer_name = "Walk-in Customer"'''
new = '''        customer_id = request.POST.get("customer_id", "").strip()
        customer = None

        if customer_id:
            customer = customers.filter(id=customer_id).first()

            if customer is None:
                messages.error(
                    request,
                    "Invalid customer selected. Please select your own customer."
                )
                return render(
                    request,
                    "add_order.html",
                    {
                        "form": OrderForm(),
                        "products": products,
                    },
                )

        customer_name = customer.name if customer else "Walk-in Customer"'''
if old not in add_section:
    raise SystemExit("ERROR: Could not find old customer-name block; no files changed.")
add_section = add_section.replace(old, new, 1)

old = '''        order = Order.objects.create(
            user=request.user,
            customer_name=customer_name,
            total_price=Decimal("0.00"),
            status="Pending",
        )'''
new = '''        order = Order.objects.create(
            user=request.user,
            customer=customer,
            customer_name=customer_name,
            total_price=Decimal("0.00"),
            status="Pending",
        )'''
if old not in add_section:
    raise SystemExit("ERROR: Could not find Order.objects.create block; no files changed.")
add_section = add_section.replace(old, new, 1)

# Populate customer dropdown again on all add-order error renders.
add_section = add_section.replace(
    '"products": products,\n',
    '"products": products,\n                        "customers": customers,\n'
)

views = views[:start] + add_section + views[end:]

old = '''    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )'''
new = '''    order = get_object_or_404(
        Order.objects.select_for_update(),
        id=id,
        user=request.user
    )'''
if old not in views:
    raise SystemExit("ERROR: Could not find edit_order order lookup; no files changed.")
views = views.replace(old, new, 1)

old = '''        product = get_object_or_404(
            Product,
            id=item.product_id,
            user=request.user
        )'''
new = '''        product = get_object_or_404(
            Product.objects.select_for_update(),
            id=item.product_id,
            user=request.user
        )'''
if old not in views:
    raise SystemExit("ERROR: Could not find delete-item product lookup; no files changed.")
views = views.replace(old, new, 1)

old = '''        product = get_object_or_404(
            Product,
            id=product_id,
            user=request.user
        )'''
new = '''        product = get_object_or_404(
            Product.objects.select_for_update(),
            id=product_id,
            user=request.user
        )'''
if old not in views:
    raise SystemExit("ERROR: Could not find add-product lookup; no files changed.")
views = views.replace(old, new, 1)

old = '''            product = item.product

            quantity_text = request.POST.get('''
new = '''            product = get_object_or_404(
                Product.objects.select_for_update(),
                id=item.product_id,
                user=request.user,
            )

            quantity_text = request.POST.get('''
if old not in views:
    raise SystemExit("ERROR: Could not find quantity-validation product line; no files changed.")
views = views.replace(old, new, 1)

old = '''            changes.append({
                "item": item,
                "new_quantity": new_quantity,'''
new = '''            changes.append({
                "item": item,
                "product": product,
                "new_quantity": new_quantity,'''
if old not in views:
    raise SystemExit("ERROR: Could not find changes.append block; no files changed.")
views = views.replace(old, new, 1)

old = '''                product = item.product

                if difference > 0:'''
new = '''                product = change["product"]

                if difference > 0:'''
if old not in views:
    raise SystemExit("ERROR: Could not find quantity-apply product line; no files changed.")
views = views.replace(old, new, 1)

old = '''                .get(
                    id=item.product.id
                )'''
new = '''                .get(
                    id=item.product.id,
                    user=request.user,
                )'''
if old not in views:
    raise SystemExit("ERROR: Could not find delete-order stock lookup; no files changed.")
views = views.replace(old, new, 1)

template = template_path.read_text(encoding="utf-8")
import re

# Template mein blank lines / indentation alag ho sakti hai, is liye
# CUSTOMER comment se PRODUCTS comment tak ka block replace karein.
pattern = re.compile(
    r"<!--\s*CUSTOMER\s*-->.*?(?=<!--\s*PRODUCTS\s*-->)",
    re.DOTALL | re.IGNORECASE,
)
new_customer_block = '''<!-- CUSTOMER -->

                <div class="mb-4">
                    <label class="form-label fw-bold">
                        👤 Select Customer
                    </label>

                    <select name="customer_id" class="form-select">
                        <option value="">Walk-in Customer</option>
                        {% for customer in customers %}
                        <option value="{{ customer.id }}">
                            {{ customer.name }} — {{ customer.phone }}
                        </option>
                        {% endfor %}
                    </select>
                </div>

                '''
updated_template, count = pattern.subn(new_customer_block, template, count=1)
if count != 1:
    raise SystemExit(
        "ERROR: CUSTOMER aur PRODUCTS sections nahi mile. Files change nahi ki gayin. "
        "Aapki files safe hain."
    )

# Saari checks pass hone ke baad hi backup aur files write hon.
shutil.copy2(views_path, views_path.with_suffix(f".py.backup_{stamp}"))
shutil.copy2(template_path, template_path.with_suffix(f".html.backup_{stamp}"))
views_path.write_text(views, encoding="utf-8")
template_path.write_text(updated_template, encoding="utf-8")

print("SUCCESS: orders/views.py and add_order.html updated.")
print("Backup copies were created beside both original files.")
print("Note: grand_profit was intentionally not changed, as requested.")
print("Next run: python manage.py check")
print("Then run: python manage.py makemigrations --check --dry-run")
