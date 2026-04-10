"""
URL configuration for gamescout project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
"""
from django.contrib import admin
from django.urls import path, include

from games.views.public import home

from django.contrib import admin
from django.urls import path, include
from django.views.generic import TemplateView
from django.http import HttpResponse
import os
from django.conf import settings

from games.views.public import home

def serve_pwa_file(request, filename):
    path = os.path.join(settings.BASE_DIR, 'static', filename)
    with open(path, 'rb') as f:
        content_type = 'application/json' if filename.endswith('.json') else 'application/javascript'
        return HttpResponse(f.read(), content_type=content_type)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('manifest.json', serve_pwa_file, {'filename': 'manifest.json'}),
    path('sw.js', serve_pwa_file, {'filename': 'sw.js'}),
    path('', home, name='home'),
    path('', include('games.urls')),
]
