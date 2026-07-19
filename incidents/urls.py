from django.urls import path
from . import views

app_name = 'incidents'

urlpatterns = [
    path('', views.incident_list, name='list'),
    path('report/', views.report_incident, name='report'),
    path('my/', views.my_incidents, name='my_incidents'),
    path('map/', views.live_map, name='live_map'),
    path('<int:pk>/', views.incident_detail, name='detail'),
    path('<int:pk>/update-status/', views.update_incident_status, name='update_status'),
    path('api/geojson/', views.api_incidents_geojson, name='api_geojson'),
    path('api/<int:pk>/status/', views.api_incident_status, name='api_status'),
]
