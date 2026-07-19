from django.contrib import admin
from .models import VolunteerProfile

@admin.register(VolunteerProfile)
class VolunteerProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'organization', 'is_available', 'total_incidents_resolved', 'last_location_update')
    list_filter = ('is_available', 'last_location_update')
    search_fields = ('user__username', 'organization')
