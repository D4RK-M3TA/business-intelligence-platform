from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.utils.safestring import mark_safe
from .models import ChurnPrediction, ChurnModelMetrics, CustomerRetentionAction, ChurnAlert
from django.utils import timezone

@admin.register(ChurnPrediction)
class ChurnPredictionAdmin(admin.ModelAdmin):
    list_display = [
        'customer_id', 'customer_name', 'risk_segment', 'churn_probability_display',
        'predicted_volume_change_display', 'current_revenue', 'potential_lost_revenue',
        'is_contacted', 'prediction_date'
    ]
    list_filter = [
        'risk_segment', 'is_contacted', 'model_version', 'prediction_date',
        ('as_of_date', admin.DateFieldListFilter)
    ]
    search_fields = ['customer_id', 'customer_name']
    readonly_fields = [
        'formatted_probability', 'formatted_volume_change', 'formatted_roi',
        'is_high_risk', 'created_at', 'updated_at'
    ]
    date_hierarchy = 'prediction_date'
    ordering = ['-prediction_date', '-churn_probability']
    
    fieldsets = (
        ('Customer Information', {
            'fields': ('customer_id', 'customer_name')
        }),
        ('Prediction Results', {
            'fields': (
                'churn_probability', 'formatted_probability', 'risk_segment',
                'predicted_volume_change_pct', 'formatted_volume_change',
                'confidence_score', 'is_high_risk'
            )
        }),
        ('Business Impact', {
            'fields': (
                'current_revenue', 'potential_lost_revenue',
                'retention_cost_estimate', 'roi_estimate', 'formatted_roi'
            )
        }),
        ('Model Information', {
            'fields': ('model_version', 'prediction_date', 'as_of_date')
        }),
        ('Analysis', {
            'fields': ('top_drivers', 'recommendations'),
            'classes': ('collapse',)
        }),
        ('Status Tracking', {
            'fields': (
                'is_contacted', 'contact_date', 'contacted_by', 'contact_notes',
                'retention_action_taken', 'action_date', 'action_result'
            )
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def churn_probability_display(self, obj):
        color = 'red' if obj.churn_probability > 0.7 else 'orange' if obj.churn_probability > 0.4 else 'green'
        percentage = f"{obj.churn_probability:.1%}"
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, percentage
        )
    churn_probability_display.short_description = 'Churn Probability'
    
    def predicted_volume_change_display(self, obj):
        color = 'red' if obj.predicted_volume_change_pct < -20 else 'orange' if obj.predicted_volume_change_pct < 0 else 'green'
        percentage = f"{obj.predicted_volume_change_pct:+.1f}%"
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, percentage
        )
    predicted_volume_change_display.short_description = 'Volume Change'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('contacted_by')
    
    actions = ['mark_as_contacted', 'mark_as_not_contacted']
    
    def mark_as_contacted(self, request, queryset):
        updated = queryset.update(is_contacted=True)
        self.message_user(request, f'{updated} predictions marked as contacted.')
    mark_as_contacted.short_description = "Mark selected predictions as contacted"
    
    def mark_as_not_contacted(self, request, queryset):
        updated = queryset.update(is_contacted=False)
        self.message_user(request, f'{updated} predictions marked as not contacted.')
    mark_as_not_contacted.short_description = "Mark selected predictions as not contacted"

@admin.register(ChurnModelMetrics)
class ChurnModelMetricsAdmin(admin.ModelAdmin):
    list_display = [
        'model_version', 'training_date', 'auc_score', 'precision', 'recall',
        'f1_score', 'total_customers', 'high_risk_customers', 'predicted_churn_rate'
    ]
    list_filter = ['training_date']
    search_fields = ['model_version']
    readonly_fields = ['created_at']
    ordering = ['-training_date']
    
    fieldsets = (
        ('Model Information', {
            'fields': ('model_version', 'training_date')
        }),
        ('Performance Metrics', {
            'fields': ('auc_score', 'precision', 'recall', 'f1_score')
        }),
        ('Business Metrics', {
            'fields': ('total_customers', 'high_risk_customers', 'predicted_churn_rate')
        }),
        ('Model Details', {
            'fields': ('feature_importance', 'config'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )
    
    def has_add_permission(self, request):
        return False  # Metrics should only be created by the training process

@admin.register(CustomerRetentionAction)
class CustomerRetentionActionAdmin(admin.ModelAdmin):
    list_display = [
        'customer_id', 'action_type', 'planned_date', 'executed_date',
        'result', 'cost', 'expected_revenue_impact', 'actual_revenue_impact'
    ]
    list_filter = [
        'action_type', 'result', 'planned_date', 'executed_date'
    ]
    search_fields = ['customer_id', 'action_description']
    readonly_fields = ['created_at', 'updated_at']
    date_hierarchy = 'planned_date'
    ordering = ['-created_at']
    
    fieldsets = (
        ('Action Information', {
            'fields': ('customer_id', 'action_type', 'action_description')
        }),
        ('Financial Impact', {
            'fields': ('cost', 'expected_revenue_impact', 'actual_revenue_impact')
        }),
        ('Execution', {
            'fields': ('planned_date', 'executed_date', 'executed_by', 'result')
        }),
        ('Details', {
            'fields': ('notes', 'churn_prediction'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('executed_by', 'churn_prediction')
    
    actions = ['mark_as_executed', 'mark_as_successful', 'mark_as_failed']
    
    def mark_as_executed(self, request, queryset):
        updated = queryset.update(executed_date=timezone.now(), executed_by=request.user)
        self.message_user(request, f'{updated} actions marked as executed.')
    mark_as_executed.short_description = "Mark selected actions as executed"
    
    def mark_as_successful(self, request, queryset):
        updated = queryset.update(result='successful')
        self.message_user(request, f'{updated} actions marked as successful.')
    mark_as_successful.short_description = "Mark selected actions as successful"
    
    def mark_as_failed(self, request, queryset):
        updated = queryset.update(result='failed')
        self.message_user(request, f'{updated} actions marked as failed.')
    mark_as_failed.short_description = "Mark selected actions as failed"

@admin.register(ChurnAlert)
class ChurnAlertAdmin(admin.ModelAdmin):
    list_display = [
        'customer_id', 'alert_type', 'severity', 'churn_probability_display',
        'is_read', 'is_resolved', 'created_at'
    ]
    list_filter = [
        'alert_type', 'severity', 'is_read', 'is_resolved', 'created_at'
    ]
    search_fields = ['customer_id', 'title', 'message']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
    
    fieldsets = (
        ('Alert Information', {
            'fields': ('customer_id', 'alert_type', 'severity', 'title', 'message')
        }),
        ('Risk Details', {
            'fields': ('churn_probability', 'risk_segment', 'churn_prediction')
        }),
        ('Status', {
            'fields': ('is_read', 'read_by', 'read_at', 'is_resolved', 'resolved_by', 'resolved_at')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )
    
    def churn_probability_display(self, obj):
        color = 'red' if obj.churn_probability > 0.7 else 'orange' if obj.churn_probability > 0.4 else 'green'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{:.1%}</span>',
            color, obj.churn_probability
        )
    churn_probability_display.short_description = 'Churn Probability'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related('read_by', 'resolved_by', 'churn_prediction')
    
    actions = ['mark_as_read', 'mark_as_resolved']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True, read_by=request.user, read_at=timezone.now())
        self.message_user(request, f'{updated} alerts marked as read.')
    mark_as_read.short_description = "Mark selected alerts as read"
    
    def mark_as_resolved(self, request, queryset):
        updated = queryset.update(is_resolved=True, resolved_by=request.user, resolved_at=timezone.now())
        self.message_user(request, f'{updated} alerts marked as resolved.')
    mark_as_resolved.short_description = "Mark selected alerts as resolved"
