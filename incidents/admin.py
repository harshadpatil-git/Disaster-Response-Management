from django.contrib import admin
from .models import Incident, IncidentTimeline

@admin.register(Incident)
class IncidentAdmin(admin.ModelAdmin):
    list_display = ('id', 'category', 'status', 'priority_score', 'people_affected', 'reported_by', 'created_at')
    list_filter = ('category', 'status', 'created_at')
    search_fields = ('description', 'address', 'reported_by__username')
    filter_horizontal = ('assigned_volunteers',)

@admin.register(IncidentTimeline)
class IncidentTimelineAdmin(admin.ModelAdmin):
    list_display = ('incident', 'actor', 'action', 'old_value', 'new_value', 'timestamp')
    list_filter = ('action', 'timestamp')
    search_fields = ('details', 'incident__description')
