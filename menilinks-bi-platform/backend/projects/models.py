from django.db import models
from django.conf import settings
from django.utils import timezone
from django.contrib.auth import get_user_model
import uuid

User = get_user_model()


class Project(models.Model):
    """Project model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    TASK_TYPE_CHOICES = [
        ('Loading', 'Loading'),
        ('Transport', 'Transport'),
        ('Washing', 'Washing'),
        ('Weighing', 'Weighing'),
        ('Crushing', 'Crushing'),
        ('Quality Testing', 'Quality Testing'),
    ]

    MATERIAL_STATUS_CHOICES = [
        ('Crushed', 'Crushed'),
        ('Uncrushed', 'Uncrushed'),
        ('Tailings', 'Tailings'),
    ]

    PROJECT_STATUS_CHOICES = [
        ('planning', 'Planning'),
        ('active', 'Active'),
        ('on_hold', 'On Hold'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    project_id = models.CharField(max_length=20, unique=True, default='')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    task_type = models.CharField(max_length=20, choices=TASK_TYPE_CHOICES, default='Loading')
    material_status = models.CharField(max_length=20, choices=MATERIAL_STATUS_CHOICES, default='Uncrushed')
    status = models.CharField(max_length=20, choices=PROJECT_STATUS_CHOICES, default='planning')
    priority = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('medium', 'Medium'),
            ('high', 'High'),
            ('urgent', 'Urgent'),
        ],
        default='medium'
    )
    start_date = models.DateField(default=timezone.now)
    end_date = models.DateField(default=timezone.now)
    duration_days = models.IntegerField(default=0)
    budget = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
    actual_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0.00)
    cost_zar = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    progress_percentage = models.IntegerField(default=0)
    load_count = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    members = models.ManyToManyField(User, related_name='projects')

    def __str__(self):
        return f"{self.project_id} - {self.name}"

    @property
    def cost_display(self):
        if self.cost_zar is None:
            return 'R 0.00'
        return f'R {self.cost_zar:,.2f}'

    class Meta:
        ordering = ['-created_at']


class Task(models.Model):
    """Task model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('not_started', 'Not Started'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('on_hold', 'On Hold'),
            ('cancelled', 'Cancelled'),
        ],
        default='not_started'
    )
    priority = models.CharField(
        max_length=20,
        choices=[
            ('low', 'Low'),
            ('medium', 'Medium'),
            ('high', 'High'),
            ('urgent', 'Urgent'),
        ],
        default='medium'
    )
    start_date = models.DateField()
    due_date = models.DateField()
    estimated_hours = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    actual_hours = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    progress_percentage = models.IntegerField(default=0)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_tasks')

    def __str__(self):
        return f"{self.name} - {self.project.name}"

    class Meta:
        ordering = ['due_date']


class Milestone(models.Model):
    """Milestone model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='milestones')
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('in_progress', 'In Progress'),
            ('completed', 'Completed'),
            ('overdue', 'Overdue'),
        ],
        default='pending'
    )
    completion_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.project.name}"

    class Meta:
        ordering = ['due_date']


class Resource(models.Model):
    """Resource model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)
    resource_type = models.CharField(
        max_length=20,
        choices=[
            ('human', 'Human Resource'),
            ('equipment', 'Equipment'),
            ('material', 'Material'),
            ('facility', 'Facility'),
        ]
    )
    description = models.TextField(blank=True)
    capacity = models.CharField(max_length=100, blank=True)
    cost_per_hour = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    availability = models.CharField(
        max_length=20,
        choices=[
            ('available', 'Available'),
            ('allocated', 'Allocated'),
            ('maintenance', 'Under Maintenance'),
            ('unavailable', 'Unavailable'),
        ],
        default='available'
    )
    skills = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.resource_type})"

    class Meta:
        ordering = ['name']


class Sales(models.Model):
    """Sales model"""
    CATEGORY_CHOICES = [
        ('Product', 'Product'),
        ('Service', 'Service'),
        ('Other', 'Other'),
    ]

    PAYMENT_METHOD_CHOICES = [
        ('Cash', 'Cash'),
        ('Card', 'Card'),
        ('Bank Transfer', 'Bank Transfer'),
        ('Other', 'Other'),
    ]

    date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    customer_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"Sale - {self.date} - {self.amount}"

    class Meta:
        ordering = ['-date']


class Expense(models.Model):
    """Expense model"""
    CATEGORY_CHOICES = [
        ('Materials', 'Materials'),
        ('Labor', 'Labor'),
        ('Equipment', 'Equipment'),
        ('Utilities', 'Utilities'),
        ('Other', 'Other'),
    ]

    date = models.DateField(default=timezone.now)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True)
    vendor_name = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"Expense - {self.date} - {self.amount}"

    class Meta:
        ordering = ['-date']
