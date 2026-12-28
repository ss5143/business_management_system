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


