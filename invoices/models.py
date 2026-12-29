from django.conf import settings
from django.db import models
from django.utils import timezone

from customers.models import Customer
from products.models import Product


def get_default_invoice_date():
    return timezone.now().date()


def get_current_fiscal_year():
    today = timezone.now().date()
    if today.month >= 7:
        start_year_bs = today.year + 56
    else:
        start_year_bs = today.year + 55
    return f"{start_year_bs}/{str(start_year_bs + 1)[-2:]}"


class Invoice(models.Model):
    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        ISSUED = "ISSUED", "Issued"
        PAID = "PAID", "Paid"
        CANCELLED = "CANCELLED", "Cancelled"

    class PaymentMethod(models.TextChoices):
        CASH = "CASH", "Cash"
        ONLINE = "ONLINE", "Online"

    class Currency(models.TextChoices):
        NPR = "NPR", "NPR"
        INR = "INR", "INR"
        USD = "USD", "USD"

    invoice_no = models.CharField(max_length=32, unique=True, blank=True)
    invoice_date = models.DateField(
        default=get_default_invoice_date,
        help_text="Business date of invoice",
    )
    fiscal_year = models.CharField(
        max_length=10, blank=True,
        help_text="e.g. 2081/82",
    )

    customer = models.ForeignKey(Customer, on_delete=models.PROTECT)
    customer_name_snapshot = models.CharField(max_length=200, blank=True)
    customer_phone_snapshot = models.CharField(max_length=20, blank=True)
    customer_address_snapshot = models.TextField(blank=True)

    delivery_address = models.TextField(blank=True)

    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.DRAFT
    )
    payment_method = models.CharField(
        max_length=16, choices=PaymentMethod.choices, default=PaymentMethod.CASH
    )
    currency = models.CharField(
        max_length=8, choices=Currency.choices, default=Currency.NPR
    )
    is_tax_invoice = models.BooleanField(default=True)

    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    paid_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    due_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount_in_words = models.CharField(max_length=255, blank=True)

    notes = models.TextField(blank=True)
    printed_count = models.PositiveIntegerField(default=0)

    issued_at = models.DateTimeField(null=True, blank=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invoices_cancelled",
    )
    cancellation_reason = models.TextField(blank=True)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="invoices_created",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return self.invoice_no or f"Invoice #{self.pk}"

    def save(self, *args, **kwargs):
        if not self.invoice_no:
            last = Invoice.objects.order_by("-id").first()
            next_id = (last.id + 1) if last else 1
            self.invoice_no = f"INV-{next_id:06d}"

        if not self.customer_name_snapshot:
            self.customer_name_snapshot = self.customer.name
            self.customer_phone_snapshot = self.customer.phone
            self.customer_address_snapshot = self.customer.address

        if not self.fiscal_year:
            self.fiscal_year = get_current_fiscal_year()

        super().save(*args, **kwargs)


class InvoiceLine(models.Model):
    invoice = models.ForeignKey(
        Invoice, related_name="lines", on_delete=models.CASCADE
    )
    product = models.ForeignKey(Product, on_delete=models.PROTECT)

    product_name_snapshot = models.CharField(max_length=200, blank=True)
    brand_name_snapshot = models.CharField(max_length=100, blank=True)
    hsn_code = models.CharField(max_length=16, blank=True)
    unit = models.CharField(max_length=8, blank=True)

    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(
        max_digits=10, decimal_places=2, blank=True, null=True
    )
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=13.00)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    warranty_months = models.PositiveIntegerField(default=0)
    warranty_type = models.CharField(max_length=16, blank=True)

    is_serialized = models.BooleanField(default=True)
    serial_number = models.CharField(max_length=128, blank=True, db_index=True)

    line_total = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.product.name} x{self.quantity}"

    def save(self, *args, **kwargs):
        if not self.product_name_snapshot:
            self.product_name_snapshot = self.product.name
            self.brand_name_snapshot = self.product.brand.name
            self.hsn_code = self.product.hsn_code
            self.unit = self.product.unit

        if self.unit_price is None:
            self.unit_price = self.product.price

        if not self.tax_rate:
            self.tax_rate = self.product.tax_rate

        if self.product.is_service:
            self.warranty_months = 0
            self.warranty_type = ""
            self.is_serialized = False
            self.serial_number = ""
        else:
            if not self.warranty_months:
                self.warranty_months = self.product.warranty_months
            if not self.warranty_type:
                self.warranty_type = self.product.warranty_type_default
            if self.is_serialized is None:
                self.is_serialized = self.product.is_serialized

        line_sub = (self.unit_price * self.quantity) - self.discount_amount
        self.tax_amount = line_sub * (self.tax_rate / 100)
        self.line_total = line_sub + self.tax_amount

        super().save(*args, **kwargs)