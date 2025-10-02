from django.contrib import admin
from .models import (
    Scenario, ScenarioVariable, ScenarioModification, CostScenario, PriceScenario,
    OperationalScenario, ScenarioResult, ScenarioComparison, SensitivityAnalysis
)


@admin.register(Scenario)
class ScenarioAdmin(admin.ModelAdmin):
    list_display = [
        'name', 'scenario_type', 'status', 'created_by', 'created_at', 
        'revenue_change', 'profit_change', 'cost_change'
    ]
    list_filter = ['scenario_type', 'status', 'created_at', 'is_public']
    search_fields = ['name', 'description', 'created_by__username']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'scenario_type', 'status')
        }),
        ('Time Period', {
            'fields': ('start_date', 'end_date')
        }),
        ('Scenario Changes', {
            'fields': ('changes',),
            'classes': ('collapse',)
        }),
        ('Access Control', {
            'fields': ('is_public', 'allowed_users')
        }),
        ('Metadata', {
            'fields': ('id', 'created_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    filter_horizontal = ['allowed_users']
    
    # Admin-only deletion policy
    def has_delete_permission(self, request, obj=None):
        """Only superusers can delete scenarios"""
        return request.user.is_superuser
    
    def get_queryset(self, request):
        """Custom queryset with deletion policy info"""
        qs = super().get_queryset(request)
        return qs
    
    def delete_view(self, request, object_id, extra_context=None):
        """Custom delete view with warning"""
        extra_context = extra_context or {}
        extra_context['deletion_warning'] = (
            "⚠️ WARNING: This will permanently delete the scenario and all associated data. "
            "This action cannot be undone. Only proceed if you are certain."
        )
        return super().delete_view(request, object_id, extra_context)
    
    def revenue_change(self, obj):
        """Display revenue change percentage"""
        impact = obj.impact if hasattr(obj, 'impact') else {}
        change = impact.get('revenueChange', 0)
        return f"{change:+.1f}%" if change else "0%"
    revenue_change.short_description = 'Revenue Change'
    
    def profit_change(self, obj):
        """Display profit change percentage"""
        impact = obj.impact if hasattr(obj, 'impact') else {}
        change = impact.get('profitChange', 0)
        return f"{change:+.1f}%" if change else "0%"
    profit_change.short_description = 'Profit Change'
    
    def cost_change(self, obj):
        """Display cost change percentage"""
        impact = obj.impact if hasattr(obj, 'impact') else {}
        change = impact.get('costChange', 0)
        return f"{change:+.1f}%" if change else "0%"
    cost_change.short_description = 'Cost Change'


@admin.register(ScenarioVariable)
class ScenarioVariableAdmin(admin.ModelAdmin):
    list_display = ['name', 'variable_type', 'data_source', 'field_name', 'is_active']
    list_filter = ['variable_type', 'is_active', 'created_at']
    search_fields = ['name', 'description', 'data_source', 'field_name']
    readonly_fields = ['id', 'created_at', 'updated_at']


@admin.register(ScenarioModification)
class ScenarioModificationAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'variable', 'modification_type', 'modification_value']
    list_filter = ['modification_type', 'created_at']
    search_fields = ['scenario__name', 'variable__name']


@admin.register(CostScenario)
class CostScenarioAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'fuel_price_change', 'labor_rate_change', 'production_efficiency']
    list_filter = ['created_at']
    search_fields = ['scenario__name']


@admin.register(PriceScenario)
class PriceScenarioAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'chrome_price_change', 'market_demand_change', 'quality_premium']
    list_filter = ['created_at']
    search_fields = ['scenario__name']


@admin.register(OperationalScenario)
class OperationalScenarioAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'production_volume_change', 'ore_grade_change', 'plant_availability']
    list_filter = ['created_at']
    search_fields = ['scenario__name']


@admin.register(ScenarioResult)
class ScenarioResultAdmin(admin.ModelAdmin):
    list_display = [
        'scenario', 'result_type', 'total_revenue', 'total_costs', 
        'net_profit', 'profit_margin', 'analysis_date'
    ]
    list_filter = ['result_type', 'analysis_date', 'created_at']
    search_fields = ['scenario__name']
    readonly_fields = ['analysis_date', 'created_at']
    
    def total_revenue(self, obj):
        """Format revenue display"""
        if obj.total_revenue:
            return f"R{obj.total_revenue:,.2f}"
        return "N/A"
    total_revenue.short_description = 'Total Revenue'
    
    def total_costs(self, obj):
        """Format costs display"""
        if obj.total_costs:
            return f"R{obj.total_costs:,.2f}"
        return "N/A"
    total_costs.short_description = 'Total Costs'
    
    def net_profit(self, obj):
        """Format profit display"""
        if obj.net_profit:
            return f"R{obj.net_profit:,.2f}"
        return "N/A"
    net_profit.short_description = 'Net Profit'


@admin.register(ScenarioComparison)
class ScenarioComparisonAdmin(admin.ModelAdmin):
    list_display = ['name', 'base_scenario', 'comparison_count', 'created_by', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    filter_horizontal = ['comparison_scenarios']
    
    def comparison_count(self, obj):
        """Display number of comparison scenarios"""
        return obj.comparison_scenarios.count()
    comparison_count.short_description = 'Comparison Scenarios'


@admin.register(SensitivityAnalysis)
class SensitivityAnalysisAdmin(admin.ModelAdmin):
    list_display = ['scenario', 'variable', 'min_change', 'max_change', 'step_size']
    list_filter = ['created_at']
    search_fields = ['scenario__name', 'variable__name']