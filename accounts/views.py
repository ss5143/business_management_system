from django.contrib.auth import authenticate, login, logout
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.csrf import ensure_csrf_cookie


def _safe_next(request):
    """Return the ?next= address only if it points to this same site."""
    next_url = request.POST.get("next") or request.GET.get("next") or ""

    if next_url and url_has_allowed_host_and_scheme(
        next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url

    return ""


@ensure_csrf_cookie
def login_user(request):

    if request.user.is_authenticated:
        return redirect("home")

    next_url = _safe_next(request)
    context = {"next": next_url}

    if request.method == "POST":

        username = request.POST.get("username", "").strip()
        password = request.POST.get("password", "")
        context["username"] = username

        if not username or not password:
            context["error"] = "Username and Password are required."
            return render(request, "login.html", context)

        user = authenticate(
            request,
            username=username,
            password=password,
        )

        if user is not None:
            login(request, user)
            return redirect(next_url or "home")

        context["error"] = "Invalid Username or Password"
        return render(request, "login.html", context)

    return render(request, "login.html", context)


def logout_user(request):
    logout(request)
    return redirect("login")
