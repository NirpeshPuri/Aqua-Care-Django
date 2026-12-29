from django.conf import settings
from django.db import models
from customers.models import Customer
from products.models import Product
from warranties.models import Warranty


class ServiceOrder(models.Model):
    class Status(models.TextChoices):
        NEW = "NEW", "New"
        IN_PROGRESS = "IN_PROGRESS", "In Progress"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class ServiceType(models.TextChoices):
        INSTALLATION = "INSTALLATION", "Installation"
        REPAIR = "REPAIR", "Repair"
        AMC = "AMC", "AMC Visit"
        FILTER_CHANGE = "FILTER_CHANGE", "Filter Change"

    service_no = models.CharField(max_length=32, unique=True, blank=True)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    serial_number = models.CharField(max_length=128, blank=True, db_index=True)

    warranty = models.ForeignKey(
        Warranty, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="service_orders", help_text="Link to warranty if under warranty"
    )
    is_under_warranty = models.BooleanField(default=False)

    service_type = models.CharField(
        max_length=16, choices=ServiceType.choices, default=ServiceType.REPAIR
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.NEW)
    customer_complaint_no = models.CharField(max_length=64, blank=True)
    reported_issue = models.TextField()
    resolution = models.TextField(blank=True)
    technician_notes = models.TextField(blank=True)

    assigned_to = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="service_orders"
    )
    scheduled_date = models.DateField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    next_service_date = models.DateField(null=True, blank=True)

    billable = models.BooleanField(default=True)
    service_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    travel_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    parts_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.service_no or f"Service #{self.pk}"

    def save(self, *args, **kwargs):
        if not self.service_no:
            last = ServiceOrder.objects.order_by("-id").first()
            next_id = (last.id + 1) if last else 1
            self.service_no = f"SRV-{next_id:06d}"
        super().save(*args, **kwargs)


class ServicePart(models.Model):
    """Spare parts / filters consumed during a service job."""

    service_order = models.ForeignKey(
        ServiceOrder, related_name="parts_used", on_delete=models.CASCADE
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    is_billable = models.BooleanField(default=True)
    serial_number = models.CharField(max_length=128, blank=True)
    notes = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"