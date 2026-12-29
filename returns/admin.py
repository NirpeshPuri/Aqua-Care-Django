from django.contrib import admin
from django.db import transaction
from django.utils import timezone
from aqua_care_pro.admin_base import ActionButtonsAdmin
from .models import ProductReturn, ServiceReturn


@admin.register(ProductReturn)
class ProductReturnAdmin(ActionButtonsAdmin):
    list_display = (
        "return_no", "invoice_line", "quantity_returned",
        "status", "restocked", "created_at",
    )
    list_filter = ("status", "restocked", "return_type")
    search_fields = ("return_no", "invoice_line__serial_number", "reason")
    readonly_fields = ("return_no", "approved_by", "approved_at", "created_at", "updated_at")
    actions = ["approve_and_restock"]

    @admin.action(description="Approve and restock inventory")
    def approve_and_restock(self, request, queryset):
        for ret in queryset:
            if ret.status == ProductReturn.Status.COMPLETED and ret.restocked:
                continue
            with transaction.atomic():
                ret.status = ProductReturn.Status.COMPLETED
                ret.approved_by = request.user
                ret.approved_at = timezone.now()
                if not ret.restocked:
                    product = ret.invoice_line.product
                    product.stock += ret.quantity_returned
                    product.save(update_fields=["stock"])
                    ret.restocked = True
                ret.save(update_fields=[
                    "status", "restocked", "approved_by", "approved_at"
                ])


@admin.register(ServiceReturn)
class ServiceReturnAdmin(ActionButtonsAdmin):
    list_display = ("return_no", "service_order", "status", "refund_amount", "approved_at")
    list_filter = ("status",)
    search_fields = ("return_no", "service_order__service_no", "reason")
    readonly_fields = ("return_no", "approved_by", "approved_at", "created_at", "updated_at")