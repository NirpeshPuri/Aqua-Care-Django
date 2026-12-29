from django.db import models
from customers.models import Customer
from invoices.models import InvoiceLine
from products.models import Product


class Warranty(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "ACTIVE", "Active"
        EXPIRED = "EXPIRED", "Expired"
        VOID = "VOID", "Void"

    class WarrantyType(models.TextChoices):
        MANUFACTURER = "MANUFACTURER", "Manufacturer"
        SHOP = "SHOP", "Shop"
        EXTENDED = "EXTENDED", "Extended"

    invoice_line = models.OneToOneField(
        InvoiceLine, on_delete=models.PROTECT, null=True, blank=True,
        help_text="Nullable for replacement units without an invoice"
    )
    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)

    serial_number = models.CharField(max_length=128, unique=True)
    warranty_card_no = models.CharField(max_length=64, blank=True)
    warranty_type = models.CharField(
        max_length=16, choices=WarrantyType.choices, default=WarrantyType.MANUFACTURER
    )
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)

    claimed_count = models.PositiveIntegerField(default=0)
    last_claim_date = models.DateField(null=True, blank=True)

    extended_from = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True, related_name="extensions"
    )
    voided_reason = models.TextField(blank=True)
    voided_at = models.DateTimeField(null=True, blank=True)
    voided_by = models.ForeignKey(
        "auth.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="warranties_voided"
    )

    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-end_date"]

    def __str__(self):
        return f"{self.serial_number} ({self.status})"