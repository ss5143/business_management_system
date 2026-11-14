from django.http import HttpResponse, JsonResponse

def pwa_manifest(request):
    return JsonResponse({
        "name": "Business Management System",
        "short_name": "Business Management System",
        "start_url": "/",
        "scope": "/",
        "display": "standalone",
        "background_color": "#0f172a",
        "theme_color": "#16a34a",
        "description": "Manage products, sales, purchases, customers and business reports.",
        "icons": [
            {"src": "/static/images/app-icon-192.png?v=3", "sizes": "192x192", "type": "image/png"},
            {"src": "/static/images/app-icon-512.png?v=3", "sizes": "512x512", "type": "image/png"}
        ]
    })

def pwa_service_worker(request):
    js = """
self.addEventListener('install', event => self.skipWaiting());
self.addEventListener('activate', event => event.waitUntil(self.clients.claim()));
"""
    response = HttpResponse(js, content_type="application/javascript")
    response["Service-Worker-Allowed"] = "/"
    response["Cache-Control"] = "no-cache"
    return response

