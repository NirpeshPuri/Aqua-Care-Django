from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Payment
from invoices.models import Invoice


def update_invoice_paid(invoice_id):
    try:
        invoice = Invoice.objects.get(pk=invoice_id)
    except Invoice.DoesNotExist:
        return
    paid = sum(p.amount for p in invoice.payments.all())
    invoice.paid_amount = paid
    invoice.due_amount = invoice.total - paid
    if paid >= invoice.total and invoice.total > 0:
        invoice.status = Invoice.Status.PAID
    invoice.save(update_fields=["paid_amount", "due_amount", "status"])


@receiver(post_save, sender=Payment)
def payment_saved(sender, instance, **kwargs):
    update_invoice_paid(instance.invoice_id)


@receiver(post_delete, sender=Payment)
def payment_deleted(sender, instance, **kwargs):
    update_invoice_paid(instance.invoice_id)