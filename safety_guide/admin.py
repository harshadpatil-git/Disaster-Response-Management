from django.contrib import admin
from .models import SafetyCategory, SafetyTip

class SafetyTipInline(admin.TabularInline):
    model = SafetyTip
    extra = 3

@admin.register(SafetyCategory)
class SafetyCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'icon', 'order')
    prepopulated_fields = {'slug': ('name',)}
    inlines = [SafetyTipInline]
