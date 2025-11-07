"""
URL configuration for django_project project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    # Add the path for our api app's URLs
    path('api/', include('api.urls')),
]
