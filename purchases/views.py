
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from .forms import PurchaseForm


@login_required(login_url="login")
def add_purchase(request):
    if request.method == "POST":
        form = PurchaseForm(request.POST, user=request.user)

        if form.is_valid():
            purchase = form.save(commit=False)
            purchase.user = request.user
            purchase.save()
            messages.success(request, "Purchase saved successfully.")

            return redirect("home")
    else:
        form = PurchaseForm(user=request.user)

    return render(request, "add_purchase.html", {"form": form})
