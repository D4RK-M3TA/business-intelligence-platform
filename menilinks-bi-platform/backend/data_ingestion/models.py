"""
Data ingestion models for handling data uploads and validation
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal
import uuid


class DataSource(models.Model):
    """Represents different data sources for the BI platform"""
    SOURCE_TYPES = [
        ('weighbridge', 'Weighbridge Logs'),
        ('crush', 'Crush Status'),
        ('expense', 'Expenses'),
        ('sales', 'Sales Data'),
        ('production', 'Production Data'),
        ('maintenance', 'Maintenance Records'),
        ('quality', 'Quality Control'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    source_type = models.CharField(max_length=20, choices=SOURCE_TYPES)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'data_sources'
    
    def __str__(self):
        return f"{self.name} ({self.get_source_type_display()})"


class WeighbridgeLog(models.Model):
    """Weighbridge data for truck loads"""
    VEHICLE_TYPES = [
        ('truck', 'Truck'),
        ('loader', 'Loader'),
        ('excavator', 'Excavator'),
    ]
    
    MATERIAL_TYPES = [
        ('chrome_ore', 'Chrome Ore'),
        ('waste', 'Waste'),
        ('overburden', 'Overburden'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    ticket_number = models.CharField(max_length=50, unique=True)
    vehicle_registration = models.CharField(max_length=20)
    vehicle_type = models.CharField(max_length=20, choices=VEHICLE_TYPES)
    driver_name = models.CharField(max_length=100)
    material_type = models.CharField(max_length=20, choices=MATERIAL_TYPES)
    source_location = models.CharField(max_length=100)
    destination = models.CharField(max_length=100)
    
    # Weight measurements
    gross_weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    tare_weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    net_weight = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Timestamps
    entry_time = models.DateTimeField()
    exit_time = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Quality data
    moisture_content = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    chrome_content = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Metadata
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'weighbridge_logs'
        ordering = ['-entry_time']
    
    def __str__(self):
        return f"Ticket {self.ticket_number} - {self.vehicle_registration}"
    
    def calculate_net_weight(self):
        """Calculate net weight if not provided"""
        if self.gross_weight and self.tare_weight:
            return self.gross_weight - self.tare_weight
        return None


class CrushStatus(models.Model):
    """Crushing plant status and production data"""
    CRUSH_STATUS = [
        ('running', 'Running'),
        ('stopped', 'Stopped'),
        ('maintenance', 'Maintenance'),
        ('breakdown', 'Breakdown'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    timestamp = models.DateTimeField()
    status = models.CharField(max_length=20, choices=CRUSH_STATUS)
    
    # Production metrics
    feed_rate = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)  # tons/hour
    product_rate = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)  # tons/hour
    power_consumption = models.DecimalField(max_digits=8, decimal_places=2, null=True, blank=True)  # kWh
    
    # Quality metrics
    product_size_distribution = models.JSONField(null=True, blank=True)  # Store size fractions
    moisture_content = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    
    # Equipment data
    crusher_type = models.CharField(max_length=50, blank=True)
    screen_size = models.CharField(max_length=20, blank=True)
    
    # Operational data
    operator = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    shift = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)
    
    class Meta:
        db_table = 'crush_status'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"Crush Status - {self.timestamp} - {self.get_status_display()}"


class Expense(models.Model):
    """Expense tracking for mining operations"""
    EXPENSE_CATEGORIES = [
        ('fuel', 'Fuel'),
        ('labor', 'Labor'),
        ('maintenance', 'Maintenance'),
        ('equipment', 'Equipment'),
        ('utilities', 'Utilities'),
        ('transport', 'Transport'),
        ('materials', 'Materials'),
        ('overhead', 'Overhead'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    category = models.CharField(max_length=20, choices=EXPENSE_CATEGORIES)
    description = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='ZAR')
    
    # Department/Project tracking
    department = models.CharField(max_length=100, blank=True)
    project = models.CharField(max_length=100, blank=True)
    
    # Approval workflow
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_expenses')
    approved_at = models.DateTimeField(null=True, blank=True)
    is_approved = models.BooleanField(default=False)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_expenses')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # File attachments
    invoice_number = models.CharField(max_length=50, blank=True)
    receipt_file = models.FileField(upload_to='expenses/receipts/', null=True, blank=True)
    
    class Meta:
        db_table = 'expenses'
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.category} - {self.description} - {self.amount}"


class SalesData(models.Model):
    """Sales and revenue tracking"""
    PRODUCT_TYPES = [
        ('chrome_concentrate', 'Chrome Concentrate'),
        ('chrome_ore', 'Chrome Ore'),
        ('by_product', 'By-Product'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    product_type = models.CharField(max_length=20, choices=PRODUCT_TYPES)
    quantity = models.DecimalField(max_digits=10, decimal_places=2)  # tons
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)  # per ton
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default='ZAR')
    
    # Customer information
    customer_name = models.CharField(max_length=100)
    customer_code = models.CharField(max_length=20, blank=True)
    
    # Quality specifications
    chrome_content = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    moisture_content = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    size_distribution = models.JSONField(null=True, blank=True)
    
    # Delivery information
    delivery_date = models.DateField(null=True, blank=True)
    delivery_method = models.CharField(max_length=50, blank=True)
    delivery_cost = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Contract information
    contract_number = models.CharField(max_length=50, blank=True)
    payment_terms = models.CharField(max_length=100, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'sales_data'
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.product_type} - {self.customer_name} - {self.date}"
    
    def save(self, *args, **kwargs):
        """Auto-calculate total amount if not provided"""
        if not self.total_amount:
            self.total_amount = self.quantity * self.unit_price
        super().save(*args, **kwargs)


class DataUpload(models.Model):
    """Track data uploads and their processing status"""
    UPLOAD_STATUS = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file_name = models.CharField(max_length=255)
    file_path = models.FileField(upload_to='data_uploads/')
    file_size = models.BigIntegerField()
    file_type = models.CharField(max_length=50)
    
    # Processing information
    status = models.CharField(max_length=20, choices=UPLOAD_STATUS, default='pending')
    records_processed = models.IntegerField(default=0)
    records_failed = models.IntegerField(default=0)
    error_message = models.TextField(blank=True)
    
    # Metadata
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    
    # Data source mapping
    data_source = models.ForeignKey(DataSource, on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        db_table = 'data_uploads'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f"{self.file_name} - {self.get_status_display()}"


class DataValidationRule(models.Model):
    """Rules for validating uploaded data"""
    RULE_TYPES = [
        ('range', 'Value Range'),
        ('required', 'Required Field'),
        ('format', 'Format Check'),
        ('reference', 'Reference Check'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    rule_type = models.CharField(max_length=20, choices=RULE_TYPES)
    field_name = models.CharField(max_length=100)
    rule_config = models.JSONField()  # Store rule-specific configuration
    is_active = models.BooleanField(default=True)
    
    # Applicable data sources
    data_sources = models.ManyToManyField(DataSource, blank=True)
    
    # Metadata
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'data_validation_rules'
    
    def __str__(self):
        return f"{self.name} - {self.field_name}"