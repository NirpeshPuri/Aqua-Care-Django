from django.contrib import admin
from aqua_care_pro.admin_base import ActionButtonsAdmin
from .models import Warranty


@admin.register(Warranty)
class WarrantyAdmin(ActionButtonsAdmin):
    list_display = ("serial_number", "customer", "product", "start_date", "end_date", "status")
    list_filter = ("status", "warranty_type")
    search_fields = ("serial_number", "customer__name", "customer__phone", "product__name")