from django.contrib import admin
from django.db.models import Sum, Avg
from django.utils.html import format_html
from .models import Project, Sales, Expense

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('project_id', 'task_type', 'material_status_tag', 'load_count', 
                   'start_date', 'end_date', 'duration_days', 'formatted_cost_zar')
    list_filter = ('task_type', 'material_status', 'start_date', 'end_date')
    search_fields = ('project_id', 'task_type')
    date_hierarchy = 'start_date'
    ordering = ('-start_date',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
    
    fieldsets = (
        ('Project Information', {
            'fields': ('project_id', 'task_type', 'load_count', 'material_status')
        }),
        ('Timeline', {
            'fields': ('start_date', 'end_date', 'duration_days')
        }),
        ('Financial', {
            'fields': ('cost_zar',)
        }),
        ('Team', {
            'fields': ('members',)
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    @admin.display(description='Material Status', ordering='material_status')
    def material_status_tag(self, obj):
        colors = {
            'Crushed': 'green',
            'Uncrushed': 'orange',
            'Tailings': 'red',
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.material_status, 'black'),
            obj.material_status
        )

    @admin.display(description='Cost (ZAR)', ordering='cost_zar')
    def formatted_cost_zar(self, obj):
        """Display cost with proper formatting and enable sorting"""
        if obj.cost_zar is None:
            return 'R 0.00'
        return f'R {obj.cost_zar:,.2f}'

    def get_queryset(self, request):
        """Override to ensure proper ordering support"""
        qs = super().get_queryset(request)
        # Add any custom ordering logic here if needed
        return qs

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context)
        
        try:
            qs = self.get_queryset(request)
            extra_context = {
                'total_cost': qs.aggregate(Sum('cost_zar'))['cost_zar__sum'],
                'avg_duration': qs.aggregate(Avg('duration_days'))['duration_days__avg'],
                'total_projects': qs.count(),
            }
            response.context_data.update(extra_context)
        except (AttributeError, KeyError):
            pass
        
        return response

    class Media:
        css = {
            'all': ['admin/css/custom_admin.css']
        }

@admin.register(Sales)
class SalesAdmin(admin.ModelAdmin):
    list_display = ('date', 'amount', 'category', 'payment_method', 'customer_name', 'created_by')
    list_filter = ('category', 'payment_method', 'date')
    search_fields = ('customer_name', 'description')
    date_hierarchy = 'date'
    ordering = ('-date',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
    
    fieldsets = (
        ('Sale Information', {
            'fields': ('date', 'amount', 'category', 'payment_method')
        }),
        ('Customer Details', {
            'fields': ('customer_name', 'description')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        })
    )

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context)
        
        try:
            qs = self.get_queryset(request)
            extra_context = {
                'total_sales': qs.aggregate(Sum('amount'))['amount__sum'],
                'total_transactions': qs.count(),
            }
            response.context_data.update(extra_context)
        except (AttributeError, KeyError):
            pass
        
        return response

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('date', 'amount', 'category', 'vendor_name', 'created_by')
    list_filter = ('category', 'date')
    search_fields = ('vendor_name', 'description')
    date_hierarchy = 'date'
    ordering = ('-date',)
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
    
    fieldsets = (
        ('Expense Information', {
            'fields': ('date', 'amount', 'category')
        }),
        ('Vendor Details', {
            'fields': ('vendor_name', 'description')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at', 'created_by'),
            'classes': ('collapse',)
        })
    )

    def changelist_view(self, request, extra_context=None):
        response = super().changelist_view(request, extra_context)
        
        try:
            qs = self.get_queryset(request)
            extra_context = {
                'total_expenses': qs.aggregate(Sum('amount'))['amount__sum'],
                'total_transactions': qs.count(),
            }
            response.context_data.update(extra_context)
        except (AttributeError, KeyError):
            pass
        
        return response
