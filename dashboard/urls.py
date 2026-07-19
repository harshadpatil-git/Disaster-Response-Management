from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('control-room/', views.control_room, name='control_room'),
    path('analytics/', views.analytics, name='analytics'),
    path('public/', views.public_transparency, name='public'),
    path('export/', views.export_csv, name='export_csv'),
    path('broadcast/', views.broadcast_alert, name='broadcast'),
    path('api/stats/', views.api_dashboard_stats, name='api_stats'),
    path('api/map/', views.api_live_map_data, name='api_map'),
]
