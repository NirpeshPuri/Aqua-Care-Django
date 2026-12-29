from django.conf import settings
from django.db import models
from products.models import Product


class StockMovement(models.Model):
    class MovementType(models.TextChoices):
        PURCHASE = "PURCHASE", "Purchase In"
        SALE = "SALE", "Sale Out"
        RETURN_IN = "RETURN_IN", "Return In"
        RETURN_OUT = "RETURN_OUT", "Return Out"
        ADJUSTMENT = "ADJUSTMENT", "Manual Adjustment"
        DAMAGE = "DAMAGE", "Damage / Loss"
        TRANSFER = "TRANSFER", "Transfer"

    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="movements")
    quantity_change = models.IntegerField(help_text="+ for in, - for out")
    movement_type = models.CharField(max_length=16, choices=MovementType.choices)
    reference_type = models.CharField(
        max_length=32, blank=True, help_text="e.g. 'invoice', 'return', 'purchase'"
    )
    reference_id = models.PositiveIntegerField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.product.sku} {self.quantity_change:+d} ({self.movement_type})"