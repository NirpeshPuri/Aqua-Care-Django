from django.contrib import admin
from aqua_care_pro.admin_base import ActionButtonsAdmin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(ActionButtonsAdmin):
    list_display = ("name", "phone", "customer_type", "city", "is_active", "created_at")
    list_filter = ("customer_type", "is_active", "city")
    search_fields = ("name", "phone", "alternate_phone", "email", "city")