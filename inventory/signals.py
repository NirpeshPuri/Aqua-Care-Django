from django.db.models.signals import pre_save, post_save
from django.dispatch import receiver

from products.models import Product
from .models import StockMovement


@receiver(pre_save, sender=Product)
def capture_previous_stock(sender, instance, **kwargs):
    if instance.pk:
        try:
            instance._previous_stock = Product.objects.get(pk=instance.pk).stock
        except Product.DoesNotExist:
            instance._previous_stock = 0
    else:
        instance._previous_stock = 0


@receiver(post_save, sender=Product)
def log_stock_change(sender, instance, created, **kwargs):
    prev = getattr(instance, "_previous_stock", 0)
    delta = instance.stock - prev
    if delta != 0:
        StockMovement.objects.create(
            product=instance,
            quantity_change=delta,
            movement_type=(
                StockMovement.MovementType.PURCHASE if delta > 0
                else StockMovement.MovementType.SALE
            ),
            notes="Auto-logged from Product.save()",
        )