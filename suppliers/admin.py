from django.contrib import admin
from aqua_care_pro.admin_base import ActionButtonsAdmin
from .models import Supplier


@admin.register(Supplier)
class SupplierAdmin(ActionButtonsAdmin):
    list_display = ("name", "phone", "contact_person", "city", "is_active")
    list_filter = ("is_active", "city")
    search_fields = ("name", "phone", "contact_person", "pan_number")