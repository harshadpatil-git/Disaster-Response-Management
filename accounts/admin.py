from django.contrib import admin
from .models import Profile

@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'phone', 'is_verified', 'sms_opt_in', 'created_at')
    list_filter = ('role', 'is_verified', 'sms_opt_in')
    search_fields = ('user__username', 'user__email', 'phone')
