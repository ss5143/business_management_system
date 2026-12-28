
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.forms import ImageField
from django.utils.http import url_has_allowed_host_and_scheme
from .models import Company


def _safe_next(request):
    next_url = request.POST.get("next") or request.GET.get("next") or ""

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url

    return ""


@login_required
def edit_company(request):
    company, created = Company.objects.get_or_create(
        user=request.user,
        defaults={
            "name": "",
            "address": "",
            "phone": "",
            "email": "",
        },
    )

    if request.method == "POST":
        company.name = request.POST.get("name", "").strip()
        company.address = request.POST.get("address", "").strip()
        company.phone = request.POST.get("phone", "").strip()
        company.email = request.POST.get("email", "").strip()
        company.website = request.POST.get("website", "").strip()

        if request.FILES.get("logo"):
            # Only accept real image files (PNG, JPG, WEBP...).
            try:
                company.logo = ImageField().clean(request.FILES["logo"])
            except ValidationError:
                messages.error(
                    request,
                    "Logo must be a valid image file (PNG, JPG or WEBP)."
                )
                return render(
                    request,
                    "company/edit_company.html",
                    {"company": company, "next_url": _safe_next(request)},
                )

        company.save()
        messages.success(
            request,
            "Company details saved successfully!"
        )

        next_url = _safe_next(request)

        if next_url:
            return redirect(next_url)

        return redirect("edit_company")

    return render(
        request,
        "company/edit_company.html",
        {"company": company, "next_url": _safe_next(request)},
    )
