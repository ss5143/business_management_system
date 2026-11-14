
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout


def login_user(request):

    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")

        if not username or not password:
            return render(request, "account/login.html", {
                "error": "Username and Password are required."
            })

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            next_url = request.POST.get("next") or request.GET.get("next")

            if next_url:
                return redirect(next_url)

            return redirect("home")

        return render(request, "account/login.html", {
            "error": "Invalid Username or Password"
        })

    return render(request, "login.html")


def logout_user(request):
    logout(request)
    return redirect("login")
