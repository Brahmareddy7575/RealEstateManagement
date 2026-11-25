from django.contrib import admin
from .models import Property, PropertyDocument, PropertyUpdate, PropertyExpense, PropertyAssignment

class PropertyDocumentInline(admin.TabularInline):
    model = PropertyDocument
    extra = 1

class PropertyUpdateInline(admin.TabularInline):
    model = PropertyUpdate
    extra = 1

class PropertyExpenseInline(admin.TabularInline):
    model = PropertyExpense
    extra = 1

class PropertyAssignmentInline(admin.TabularInline):
    model = PropertyAssignment
    extra = 1

@admin.register(Property)
class PropertyAdmin(admin.ModelAdmin):
    list_display = ('PropertyID', 'llc_name', 'property_address', 'status', 'Crew', 'RehabBudget', 'SellerProceeds', 'price', 'buy_date', 'sale_price', 'sell_date', 'is_deleted')
    list_filter = ('is_deleted', 'status', 'buy_date', 'sell_date')
    search_fields = ('llc_name', 'property_address', 'seller', 'lender', 'status', 'Crew')
    inlines = [PropertyDocumentInline, PropertyUpdateInline, PropertyExpenseInline, PropertyAssignmentInline]

@admin.register(PropertyDocument)
class PropertyDocumentAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'document_name', 'document_type', 'file', 'uploaded_by', 'uploaded_at')
    list_filter = ('document_type', 'uploaded_at')
    search_fields = ('document_name', 'property__property_address', 'property__llc_name')

@admin.register(PropertyUpdate)
class PropertyUpdateAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'update_type', 'updated_by', 'created_at')
    list_filter = ('update_type', 'created_at')
    search_fields = ('notes', 'property__property_address')

@admin.register(PropertyExpense)
class PropertyExpenseAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'expense_type', 'amount', 'expense_date', 'payee')
    list_filter = ('expense_type', 'expense_date')
    search_fields = ('payee', 'notes', 'property__property_address')

@admin.register(PropertyAssignment)
class PropertyAssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'property', 'assigned_user', 'crew_name', 'role', 'assigned_date')
    list_filter = ('role', 'assigned_date')
    search_fields = ('crew_name', 'role', 'property__property_address')
