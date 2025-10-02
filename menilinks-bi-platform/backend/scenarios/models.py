from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid


class Scenario(models.Model):
    """Base scenario for what-if analysis"""
    SCENARIO_TYPES = [
        ('cost', 'Cost Scenario'),
        ('price', 'Price Scenario'),
        ('operational', 'Operational Scenario'),
        ('market', 'Market Scenario'),
        ('volume', 'Volume Scenario'),
        ('combined', 'Combined Scenario'),
    ]
    
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('archived', 'Archived'),
        ('deleted', 'Deleted'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    scenario_type = models.CharField(max_length=20, choices=SCENARIO_TYPES)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    
    # Time period
    start_date = models.DateField()
    end_date = models.DateField()
    
    # Base scenario reference
    base_scenario = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='variations')
    
    # Access control
    is_public = models.BooleanField(default=False)
    allowed_users = models.ManyToManyField(User, blank=True, related_name='scenarios')
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_scenarios')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Scenario changes for what-if analysis
    changes = models.JSONField(default=dict, blank=True, help_text="JSON object containing scenario modifications")
    
    class Meta:
        db_table = 'scenarios'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_scenario_type_display()})"


class ScenarioVariable(models.Model):
    """Variables that can be modified in scenarios"""
    VARIABLE_TYPES = [
        ('cost', 'Cost Variable'),
        ('price', 'Price Variable'),
        ('volume', 'Volume Variable'),
        ('efficiency', 'Efficiency Variable'),
        ('rate', 'Rate Variable'),
        ('percentage', 'Percentage Variable'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField()
    variable_type = models.CharField(max_length=20, choices=VARIABLE_TYPES)
    
    # Variable configuration
    data_source = models.CharField(max_length=100, help_text="Source table or model")
    field_name = models.CharField(max_length=100, help_text="Field to modify")
    base_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    unit = models.CharField(max_length=20, blank=True)
    
    # Constraints
    min_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    max_value = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_scenario_variables')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'scenario_variables'
    
    def __str__(self):
        return f"{self.name} ({self.get_variable_type_display()})"


class ScenarioModification(models.Model):
    """Specific modifications to variables in a scenario"""
    MODIFICATION_TYPES = [
        ('absolute', 'Absolute Change'),
        ('percentage', 'Percentage Change'),
        ('multiplier', 'Multiplier'),
        ('replacement', 'Replacement Value'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name='modifications')
    variable = models.ForeignKey(ScenarioVariable, on_delete=models.CASCADE)
    
    # Modification details
    modification_type = models.CharField(max_length=20, choices=MODIFICATION_TYPES)
    modification_value = models.DecimalField(max_digits=15, decimal_places=4)
    
    # Time period for the modification
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    # Conditions (optional)
    conditions = models.JSONField(default=dict, help_text="Conditions when this modification applies")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'scenario_modifications'
        unique_together = ['scenario', 'variable']
    
    def __str__(self):
        return f"{self.scenario.name} - {self.variable.name}: {self.modification_value}"


class CostScenario(models.Model):
    """Specific cost scenario configurations"""
    COST_CATEGORIES = [
        ('fuel', 'Fuel Costs'),
        ('labor', 'Labor Costs'),
        ('maintenance', 'Maintenance Costs'),
        ('equipment', 'Equipment Costs'),
        ('utilities', 'Utility Costs'),
        ('transport', 'Transport Costs'),
        ('materials', 'Material Costs'),
        ('overhead', 'Overhead Costs'),
        ('other', 'Other Costs'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    scenario = models.OneToOneField(Scenario, on_delete=models.CASCADE, related_name='cost_scenario')
    
    # Cost assumptions
    fuel_price_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in fuel price")
    labor_rate_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in labor rates")
    maintenance_cost_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in maintenance costs")
    equipment_cost_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in equipment costs")
    utility_cost_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in utility costs")
    
    # Operational assumptions
    production_efficiency = models.DecimalField(max_digits=5, decimal_places=2, default=100, help_text="Production efficiency percentage")
    equipment_utilization = models.DecimalField(max_digits=5, decimal_places=2, default=100, help_text="Equipment utilization percentage")
    
    # Additional cost factors
    inflation_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Annual inflation rate")
    exchange_rate_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Exchange rate change percentage")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'cost_scenarios'
    
    def __str__(self):
        return f"Cost Scenario: {self.scenario.name}"


class PriceScenario(models.Model):
    """Specific price scenario configurations"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    scenario = models.OneToOneField(Scenario, on_delete=models.CASCADE, related_name='price_scenario')
    
    # Price assumptions
    chrome_price_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in chrome price")
    by_product_price_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in by-product prices")
    
    # Market assumptions
    market_demand_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in market demand")
    competitor_price_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in competitor prices")
    
    # Quality premium/discount
    quality_premium = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Quality premium percentage")
    
    # Contract terms
    contract_price_escalation = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Annual price escalation percentage")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'price_scenarios'
    
    def __str__(self):
        return f"Price Scenario: {self.scenario.name}"


class OperationalScenario(models.Model):
    """Specific operational scenario configurations"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    scenario = models.OneToOneField(Scenario, on_delete=models.CASCADE, related_name='operational_scenario')
    
    # Production assumptions
    production_volume_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in production volume")
    ore_grade_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in ore grade")
    recovery_rate_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in recovery rate")
    
    # Operational efficiency
    plant_availability = models.DecimalField(max_digits=5, decimal_places=2, default=100, help_text="Plant availability percentage")
    crushing_efficiency = models.DecimalField(max_digits=5, decimal_places=2, default=100, help_text="Crushing efficiency percentage")
    washing_efficiency = models.DecimalField(max_digits=5, decimal_places=2, default=100, help_text="Washing efficiency percentage")
    
    # Workforce assumptions
    workforce_size_change = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Percentage change in workforce size")
    shift_pattern_change = models.CharField(max_length=50, blank=True, help_text="Changes to shift patterns")
    
    # Equipment assumptions
    new_equipment_investment = models.DecimalField(max_digits=15, decimal_places=2, default=0, help_text="New equipment investment amount")
    equipment_upgrade_impact = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Equipment upgrade efficiency impact")
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'operational_scenarios'
    
    def __str__(self):
        return f"Operational Scenario: {self.scenario.name}"


class ScenarioResult(models.Model):
    """Results of scenario analysis"""
    RESULT_TYPES = [
        ('financial', 'Financial Results'),
        ('operational', 'Operational Results'),
        ('combined', 'Combined Results'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name='results')
    result_type = models.CharField(max_length=20, choices=RESULT_TYPES)
    
    # Financial metrics
    total_revenue = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    total_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    gross_profit = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    net_profit = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    profit_margin = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Operational metrics
    total_production = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    average_grade = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    recovery_rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Cost breakdown
    fuel_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    labor_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    maintenance_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    equipment_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    utility_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    transport_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    overhead_costs = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    # Comparison with base scenario
    revenue_change = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    cost_change = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    profit_change = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Analysis period
    analysis_date = models.DateTimeField(auto_now_add=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'scenario_results'
        ordering = ['-analysis_date']
    
    def __str__(self):
        return f"{self.scenario.name} - {self.get_result_type_display()}"


class ScenarioComparison(models.Model):
    """Comparison between multiple scenarios"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    # Scenarios to compare
    base_scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name='base_comparisons')
    comparison_scenarios = models.ManyToManyField(Scenario, related_name='comparison_analyses')
    
    # Comparison metrics
    comparison_metrics = models.JSONField(default=list, help_text="List of metrics to compare")
    
    # Results
    comparison_results = models.JSONField(default=dict, help_text="Comparison results")
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_scenario_comparisons')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'scenario_comparisons'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Comparison: {self.name}"


class SensitivityAnalysis(models.Model):
    """Sensitivity analysis for key variables"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    scenario = models.ForeignKey(Scenario, on_delete=models.CASCADE, related_name='sensitivity_analyses')
    variable = models.ForeignKey(ScenarioVariable, on_delete=models.CASCADE)
    
    # Analysis parameters
    min_change = models.DecimalField(max_digits=5, decimal_places=2, help_text="Minimum percentage change")
    max_change = models.DecimalField(max_digits=5, decimal_places=2, help_text="Maximum percentage change")
    step_size = models.DecimalField(max_digits=5, decimal_places=2, help_text="Step size for analysis")
    
    # Results
    sensitivity_results = models.JSONField(default=dict, help_text="Sensitivity analysis results")
    
    # Key findings
    most_sensitive_range = models.CharField(max_length=100, blank=True)
    break_even_point = models.DecimalField(max_digits=15, decimal_places=4, null=True, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_sensitivity_analyses')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'sensitivity_analyses'
        unique_together = ['scenario', 'variable']
    
    def __str__(self):
        return f"Sensitivity: {self.scenario.name} - {self.variable.name}"
