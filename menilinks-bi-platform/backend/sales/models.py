from django.db import models
from django.contrib.auth import get_user_model
from customers.models import Customer, Contact
import uuid

User = get_user_model()


class Sale(models.Model):
    """Basic sale model"""
    sale_id = models.CharField(max_length=20, unique=True, null=True, blank=True, help_text="Unique sale identifier")
    sale_date = models.DateField()
    customer = models.CharField(max_length=255)
    material_status = models.CharField(max_length=50)
    quantity_kg = models.DecimalField(max_digits=10, decimal_places=2)
    sale_price_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    cost_price_per_kg = models.DecimalField(max_digits=10, decimal_places=2)
    revenue = models.DecimalField(max_digits=15, decimal_places=2)
    direct_cost = models.DecimalField(max_digits=15, decimal_places=2)
    gross_profit = models.DecimalField(max_digits=15, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    def __str__(self):
        return f"{self.sale_id} - {self.customer} - {self.sale_date}"

    def save(self, *args, **kwargs):
        """Auto-assign a stable human-readable sale_id when missing.

        We first save to obtain a primary key, then backfill `sale_id` using
        a deterministic format based on the date and the database id. This
        runs only once per record when `sale_id` is empty, avoiding recursion
        by using a second, targeted update.
        """
        creating_without_id = not self.sale_id and not self.pk
        super().save(*args, **kwargs)
        if not self.sale_id:
            # Ensure we have a pk after initial save
            pk_component = f"{self.pk:06d}" if self.pk else "000000"
            date_component = self.sale_date.strftime("%Y%m%d") if self.sale_date else "00000000"
            generated_id = f"S-{date_component}-{pk_component}"
            if self.sale_id != generated_id:
                self.sale_id = generated_id
                super().save(update_fields=["sale_id"]) 


class Expense(models.Model):
    """Expense model"""
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='expenses')
    labor_expense = models.DecimalField(max_digits=10, decimal_places=2)
    utilities_expense = models.DecimalField(max_digits=10, decimal_places=2)
    maintenance_expense = models.DecimalField(max_digits=10, decimal_places=2)
    chemicals_expense = models.DecimalField(max_digits=10, decimal_places=2)
    admin_expense = models.DecimalField(max_digits=10, decimal_places=2)
    total_expense = models.DecimalField(max_digits=10, decimal_places=2)
    net_profit = models.DecimalField(max_digits=15, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True, null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True, null=True, blank=True)

    def __str__(self):
        return f"Expenses for {self.sale}"


class Order(models.Model):
    """Sales order model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order_number = models.CharField(max_length=100, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='orders')
    contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True)
    order_date = models.DateField()
    delivery_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('pending', 'Pending'),
            ('confirmed', 'Confirmed'),
            ('processing', 'Processing'),
            ('shipped', 'Shipped'),
            ('delivered', 'Delivered'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft'
    )
    total_amount = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=3, default='ZAR')
    payment_terms = models.CharField(max_length=100, blank=True)
    shipping_address = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"Order {self.order_number} - {self.customer.name}"

    class Meta:
        ordering = ['-order_date']


class Invoice(models.Model):
    """Invoice model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    invoice_number = models.CharField(max_length=100, unique=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='invoices')
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='invoices')
    invoice_date = models.DateField()
    due_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('sent', 'Sent'),
            ('paid', 'Paid'),
            ('overdue', 'Overdue'),
            ('cancelled', 'Cancelled'),
        ],
        default='draft'
    )
    subtotal = models.DecimalField(max_digits=15, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=3, default='ZAR')
    payment_method = models.CharField(max_length=50, blank=True)
    payment_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"Invoice {self.invoice_number} - {self.customer.name}"

    class Meta:
        ordering = ['-invoice_date']


class Quotation(models.Model):
    """Quotation model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    quotation_number = models.CharField(max_length=100, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='quotations')
    contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True)
    quotation_date = models.DateField()
    valid_until = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=[
            ('draft', 'Draft'),
            ('sent', 'Sent'),
            ('accepted', 'Accepted'),
            ('rejected', 'Rejected'),
            ('expired', 'Expired'),
        ],
        default='draft'
    )
    subtotal = models.DecimalField(max_digits=15, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=3, default='ZAR')
    terms_conditions = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"Quotation {self.quotation_number} - {self.customer.name}"

    class Meta:
        ordering = ['-quotation_date']


class Opportunity(models.Model):
    """Sales opportunity model"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    opportunity_number = models.CharField(max_length=100, unique=True)
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, related_name='opportunities')
    contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    stage = models.CharField(
        max_length=20,
        choices=[
            ('prospecting', 'Prospecting'),
            ('qualification', 'Qualification'),
            ('proposal', 'Proposal'),
            ('negotiation', 'Negotiation'),
            ('closed_won', 'Closed Won'),
            ('closed_lost', 'Closed Lost'),
        ],
        default='prospecting'
    )
    probability = models.IntegerField(default=0, help_text="Probability percentage (0-100)")
    expected_value = models.DecimalField(max_digits=15, decimal_places=2)
    currency = models.CharField(max_length=3, default='ZAR')
    expected_close_date = models.DateField()
    source = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE)

    def __str__(self):
        return f"Opportunity {self.opportunity_number} - {self.customer.name}"

    class Meta:
        ordering = ['-created_at']
