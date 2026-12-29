from django.contrib import admin
from aqua_care_pro.admin_base import ActionButtonsAdmin
from unfold.admin import TabularInline
from .models import ServiceOrder, ServicePart


class ServicePartInline(TabularInline):
    model = ServicePart
    extra = 0
    fields = ("product", "quantity", "unit_price", "is_billable", "serial_number", "notes")


@admin.register(ServiceOrder)
class ServiceOrderAdmin(ActionButtonsAdmin):
    list_display = (
        "service_no", "customer", "product", "service_type",
        "status", "is_under_warranty", "assigned_to", "scheduled_date",
    )
    list_filter = ("status", "service_type", "is_under_warranty")
    search_fields = ("service_no", "customer__name", "customer__phone", "serial_number")
    readonly_fields = ("service_no", "created_at", "updated_at")
    inlines = [ServicePartInline]


@admin.register(ServicePart)
class ServicePartAdmin(ActionButtonsAdmin):
    list_display = ("service_order", "product", "quantity", "unit_price", "is_billable")
    search_fields = ("service_order__service_no", "product__name")