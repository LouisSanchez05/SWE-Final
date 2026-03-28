"""
URL configuration for se_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
https://docs.djangoproject.com/en/6.0/topics/http/urls/
"""

from django.contrib import admin
from django.urls import include, path
from django.shortcuts import redirect
from django.conf import settings
from django.conf.urls.static import static

def login_redirect(request):
    return redirect("/accounts/google/login/")


urlpatterns = [
        path("", login_redirect, name="home"),

    path("", include("cio_app.urls")),
    path("admin/", admin.site.urls),
    path("accounts/", include("allauth.urls")),
]

# For local image fetching:
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)