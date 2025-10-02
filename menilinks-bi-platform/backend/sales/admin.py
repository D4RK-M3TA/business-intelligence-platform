from django.contrib import admin
from .models import Sale, Expense

class ExpenseInline(admin.TabularInline):
    model = Expense
    extra = 0

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('sale_id', 'sale_date', 'customer', 'material_status', 'quantity_kg', 'revenue', 'gross_profit')
    list_filter = ('sale_date', 'customer', 'material_status')
    search_fields = ('sale_id', 'customer', 'material_status')
    readonly_fields = ('sale_id', 'created_at', 'updated_at')
    inlines = [ExpenseInline]
    
    fieldsets = (
        ('Sale Information', {
            'fields': ('sale_id', 'sale_date', 'customer', 'material_status')
        }),
        ('Financial Details', {
            'fields': ('quantity_kg', 'sale_price_per_kg', 'cost_price_per_kg', 'revenue', 'direct_cost', 'gross_profit')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('sale', 'sale_id', 'labor_expense', 'utilities_expense', 'maintenance_expense', 'total_expense', 'net_profit')
    list_filter = ('sale__sale_date', 'sale__customer')
    search_fields = ('sale__sale_id', 'sale__customer')
    readonly_fields = ('created_at', 'updated_at')
    
    def sale_id(self, obj):
        return obj.sale.sale_id if obj.sale else 'N/A'
    sale_id.short_description = 'Sale ID'
    
    fieldsets = (
        ('Expense Information', {
            'fields': ('sale', 'labor_expense', 'utilities_expense', 'maintenance_expense', 'chemicals_expense', 'admin_expense')
        }),
        ('Financial Summary', {
            'fields': ('total_expense', 'net_profit')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
