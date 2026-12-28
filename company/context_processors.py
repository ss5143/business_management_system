from .models import Company


def company(request):
    """Make the signed-in user's company available to every template."""
    user = getattr(request, "user", None)

    if not user or not user.is_authenticated:
        return {}

    return {
        "current_company": Company.objects.filter(user=user).first(),
    }
