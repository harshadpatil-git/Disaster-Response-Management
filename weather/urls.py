from django.urls import path
from . import views

app_name = 'weather'

urlpatterns = [
    path('map/', views.weather_map, name='map'),
    path('api/weather/', views.api_weather, name='api_weather'),
    path('api/alerts/', views.api_weather_alerts, name='api_alerts'),
]
