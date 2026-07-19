from django.contrib import admin
from .models import WeatherCache, WeatherAlertThreshold

@admin.register(WeatherCache)
class WeatherCacheAdmin(admin.ModelAdmin):
    list_display = ('latitude', 'longitude', 'fetched_at')
    ordering = ('-fetched_at',)

@admin.register(WeatherAlertThreshold)
class WeatherAlertThresholdAdmin(admin.ModelAdmin):
    list_display = ('parameter', 'comparison', 'threshold_value', 'is_active')
    list_filter = ('parameter', 'is_active')
