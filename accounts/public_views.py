from django.shortcuts import render
from company.models import Company


def public_home(request):
    return render(request, "landing.html")


def privacy_policy(request):
    return render(request, "privacy_policy.html")


def terms_conditions(request):
    return render(request, "terms_conditions.html")


def contact_us(request):
    company = Company.objects.filter(
        email__gt=""
    ).order_by("id").first()

    return render(request, "contact.html", {
        "company": company,
    })


def about_us(request):
    return render(request, "about.html")


def inventory_article(request):
    return render(
        request,
        "articles/inventory-management.html"
    )


def stock_article(request):
    return render(
        request,
        "articles/stock-management.html"
    )


def inventory_control_article(request):
    return render(
        request,
        "articles/inventory-control.html"
    )


def warehouse_article(request):
    return render(
        request,
        "articles/warehouse-management.html"
    )
