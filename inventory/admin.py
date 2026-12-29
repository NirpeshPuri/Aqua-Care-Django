from django.contrib import admin
from aqua_care_pro.admin_base import ActionButtonsAdmin
from .models import StockMovement


@admin.register(StockMovement)
class StockMovementAdmin(ActionButtonsAdmin):
    list_display = (
        "product", "quantity_change", "movement_type",
        "reference_type", "created_at",
    )
    list_filter = ("movement_type", "created_at")
    search_fields = ("product__name", "product__sku", "notes")
    readonly_fields = (
        "product", "quantity_change", "movement_type",
        "reference_type", "reference_id", "created_by", "created_at",
    )