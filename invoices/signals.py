from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.utils import timezone
from dateutil.relativedelta import relativedelta

from .models import Invoice, InvoiceLine


def recalc_invoice(invoice_id):
    try:
        invoice = Invoice.objects.get(pk=invoice_id)
    except Invoice.DoesNotExist:
        return

    subtotal = 0
    tax_total = 0
    for line in invoice.lines.all():
        line_sub = (line.unit_price * line.quantity) - line.discount_amount
        line_tax = line_sub * (line.tax_rate / 100)
        subtotal += line_sub
        tax_total += line_tax
        expected_total = line_sub + line_tax
        if line.line_total != expected_total:
            line.line_total = expected_total
            line.tax_amount = line_tax
            line.save(update_fields=["line_total", "tax_amount"])

    invoice.subtotal = subtotal
    invoice.tax_amount = tax_total
    invoice.total = subtotal + tax_total - invoice.discount_amount
    invoice.due_amount = invoice.total - invoice.paid_amount
    invoice.save(update_fields=["subtotal", "tax_amount", "total", "due_amount"])


@receiver(post_save, sender=InvoiceLine)
def line_saved(sender, instance, **kwargs):
    recalc_invoice(instance.invoice_id)


@receiver(post_delete, sender=InvoiceLine)
def line_deleted(sender, instance, **kwargs):
    recalc_invoice(instance.invoice_id)


@receiver(post_save, sender=Invoice)
def handle_invoice_issued(sender, instance, created, **kwargs):
    if instance.status != Invoice.Status.ISSUED:
        return

    if instance.issued_at is None:
        instance.issued_at = timezone.now()
        instance.save(update_fields=["issued_at"])

    from warranties.models import Warranty
    from inventory.models import StockMovement

    for line in instance.lines.all():
        if line.product.category != line.product.Category.SERVICE:
            product = line.product
            product.stock -= line.quantity
            product.save(update_fields=["stock"])
            StockMovement.objects.create(
                product=product,
                quantity_change=-line.quantity,
                movement_type=StockMovement.MovementType.SALE,
                reference_type="invoice",
                reference_id=instance.id,
                notes=f"Auto from {instance.invoice_no}",
            )

        if line.product.is_service:
            continue
        if not line.serial_number:
            continue
        if Warranty.objects.filter(serial_number=line.serial_number).exists():
            continue

        months = line.warranty_months or line.product.warranty_months
        start = instance.issued_at.date()
        end = start + relativedelta(months=months)
        Warranty.objects.create(
            invoice_line=line,
            customer=instance.customer,
            product=line.product,
            serial_number=line.serial_number,
            warranty_type=line.warranty_type or Warranty.WarrantyType.MANUFACTURER,
            start_date=start,
            end_date=end,
            status=Warranty.Status.ACTIVE,
        )