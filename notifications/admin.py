from django.contrib import admin
from .models import AlertLog, Notification

@admin.register(AlertLog)
class AlertLogAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'channel', 'subject', 'is_read', 'sent_at')
    list_filter = ('channel', 'is_read', 'sent_at')
    search_fields = ('recipient__username', 'subject', 'message')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__username', 'title', 'message')
