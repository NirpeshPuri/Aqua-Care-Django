from django.contrib import admin
from aqua_care_pro.admin_base import ActionButtonsAdmin
from .models import Brand


@admin.register(Brand)
class BrandAdmin(ActionButtonsAdmin):
    list_display = ("name", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name",)