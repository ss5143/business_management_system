
from django.contrib import admin
from django.views.generic import TemplateView
from django.contrib.sitemaps.views import sitemap
from accounts.sitemaps import PublicPagesSitemap
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .pwa import pwa_manifest, pwa_service_worker
from accounts import views, public_views
from django.views.static import serve

urlpatterns = [
    path("ads.txt", TemplateView.as_view(template_name="ads.txt", content_type="text/plain"), name="ads_txt"),
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain"), name="robots_txt"),
    path("sitemap.xml", sitemap, {"sitemaps": {"public": PublicPagesSitemap}}, name="django.contrib.sitemaps.views.sitemap"),
    path("", public_views.public_home, name="public_home"),
    path("manifest.json", pwa_manifest, name="pwa_manifest"),
    path("service-worker.js", pwa_service_worker, name="pwa_service_worker"),

    # Custom login page - Allauth se pehle
    path("accounts/login/", views.login_user, name="account_login"),

    path("accounts/", include("allauth.urls")),
    path("", include("accounts.public_urls")),

    path("admin/", admin.site.urls),
    path("company/", include("company.urls")),

    path("dashboard/", include("products.urls")),
    path("", include("orders.urls")),
    path("", include("purchases.urls")),

    path("suppliers/", include("suppliers.urls")),
    path("customers/", include("customers.urls")),
    path("reports/", include("reports.urls")),

    path("", include("accounts.urls")),
]
# Media files
urlpatterns += [
    path(
        "media/<path:path>",
        serve,
        {"document_root": settings.MEDIA_ROOT},
    ),
]
if settings.DEBUG:
    urlpatterns += static(
        settings.STATIC_URL,
        document_root=settings.BUNDLE_DIR / "static"
    )

    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
