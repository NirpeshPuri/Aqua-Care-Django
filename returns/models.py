from django.conf import settings
from django.db import models
from customers.models import Customer
from invoices.models import InvoiceLine
from products.models import Product
from services.models import ServiceOrder


class ProductReturn(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        COMPLETED = "COMPLETED", "Completed"
        REJECTED = "REJECTED", "Rejected"

    class ReturnType(models.TextChoices):
        REFUND = "REFUND", "Refund"
        REPLACEMENT = "REPLACEMENT", "Replacement"
        STORE_CREDIT = "STORE_CREDIT", "Store Credit"

    return_no = models.CharField(max_length=32, unique=True, blank=True)
    return_date = models.DateField(help_text="Business date of return")

    invoice_line = models.ForeignKey(InvoiceLine, on_delete=models.PROTECT)
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    serial_number = models.CharField(max_length=128, blank=True, db_index=True)

    quantity_returned = models.PositiveIntegerField(default=1)
    return_type = models.CharField(
        max_length=16, choices=ReturnType.choices, default=ReturnType.REFUND
    )
    reason = models.TextField()
    inspection_notes = models.TextField(blank=True)

    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    credit_note_no = models.CharField(max_length=32, blank=True)
    warranty_voided = models.BooleanField(default=False)
    restocked = models.BooleanField(default=False)

    replacement_invoice_line = models.ForeignKey(
        InvoiceLine, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="replaced_by_returns"
    )

    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="returns_received"
    )
    inspected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="returns_inspected"
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="product_returns_approved"
    )
    approved_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.return_no or f"Return #{self.pk}"

    def save(self, *args, **kwargs):
        if not self.return_no:
            last = ProductReturn.objects.order_by("-id").first()
            next_id = (last.id + 1) if last else 1
            self.return_no = f"RET-{next_id:06d}"
        super().save(*args, **kwargs)


class ServiceReturn(models.Model):
    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        APPROVED = "APPROVED", "Approved"
        REJECTED = "REJECTED", "Rejected"

    return_no = models.CharField(max_length=32, unique=True, blank=True)
    return_date = models.DateField(help_text="Business date of cancellation")

    service_order = models.ForeignKey(
        ServiceOrder, on_delete=models.PROTECT, related_name="returns"
    )
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    reason = models.TextField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.PENDING)
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    notes = models.TextField(blank=True)

    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="service_returns_approved"
    )
    approved_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.return_no or f"ServiceReturn #{self.pk}"

    def save(self, *args, **kwargs):
        if not self.return_no:
            last = ServiceReturn.objects.order_by("-id").first()
            next_id = (last.id + 1) if last else 1
            self.return_no = f"SRT-{next_id:06d}"
        super().save(*args, **kwargs)