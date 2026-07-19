from django.contrib import admin
from .models import NearbyFeature, RescuePlanLog

@admin.register(NearbyFeature)
class NearbyFeatureAdmin(admin.ModelAdmin):
    list_display = ('name', 'feature_type', 'latitude', 'longitude', 'capacity')
    list_filter = ('feature_type',)
    search_fields = ('name', 'description')

@admin.register(RescuePlanLog)
class RescuePlanLogAdmin(admin.ModelAdmin):
    list_display = ('incident', 'user', 'generated_at')
    list_filter = ('generated_at',)
    search_fields = ('plan_text', 'input_summary')
