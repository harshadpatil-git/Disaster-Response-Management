"""
Relief-Care URL Configuration

Root URL router — includes all app URL configurations.
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    path('accounts/', include('accounts.urls')),
    path('incidents/', include('incidents.urls')),
    path('volunteers/', include('volunteers.urls')),
    path('resources/', include('resources.urls')),
    path('notifications/', include('notifications.urls')),
    path('weather/', include('weather.urls')),
    path('rescue-ai/', include('rescue_ai.urls')),
    path('safety-guide/', include('safety_guide.urls')),
    path('dashboard/', include('dashboard.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
