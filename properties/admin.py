from django.contrib import admin
from .models import Property

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('llc_name', 'property_address', 'price', 'buy_date', 'created_at')
    search_fields = ('llc_name', 'property_address')

