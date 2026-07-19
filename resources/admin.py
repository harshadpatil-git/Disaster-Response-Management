from django.contrib import admin
from .models import ResourceInventory, ResourceDispatch

@admin.register(ResourceInventory)
class ResourceInventoryAdmin(admin.ModelAdmin):
    list_display = ('ngo', 'resource_type', 'quantity', 'low_stock_threshold', 'last_updated')
    list_filter = ('resource_type', 'ngo')
    search_fields = ('ngo__username',)

@admin.register(ResourceDispatch)
class ResourceDispatchAdmin(admin.ModelAdmin):
    list_display = ('inventory', 'incident', 'quantity_dispatched', 'dispatched_by', 'dispatched_at')
    list_filter = ('inventory__resource_type', 'dispatched_at')
    search_fields = ('notes', 'incident__description')
