"""Root URL configuration.

The build-result endpoint is internal only (README section 7) and must not be
exposed through the public gateway.
"""
from django.contrib import admin
from django.urls import include, path
from django.http import JsonResponse

urlpatterns = [
    path("health", lambda request: JsonResponse({"status": "ok"})),
    path("admin/", admin.site.urls),
    path("", include("builds.urls")),
]
