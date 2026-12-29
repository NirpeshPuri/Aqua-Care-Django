from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from unfold.admin import ModelAdmin


class ActionButtonsAdmin(ModelAdmin):
    """
    Adds View / Edit / Delete buttons to every row in list_display.
    Subclass: `class XAdmin(ActionButtonsAdmin):`
    """

    def get_list_display(self, request):
        base = list(super().get_list_display(request))
        if "row_actions" not in base:
            base.append("row_actions")
        return base

    @admin.display(description="Actions")
    def row_actions(self, obj):
        view_url = f"../../../{obj._meta.app_label}/{obj._meta.model_name}/{obj.pk}/change/"
        edit_url = f"../../../{obj._meta.app_label}/{obj._meta.model_name}/{obj.pk}/change/"
        delete_url = f"../../../{obj._meta.app_label}/{obj._meta.model_name}/{obj.pk}/delete/"

        # Slightly safer: build from admin url
        try:
            from django.urls import reverse
            view_url = reverse(
                f"admin:{obj._meta.app_label}_{obj._meta.model_name}_change",
                args=[obj.pk],
            )
            edit_url = view_url
            delete_url = reverse(
                f"admin:{obj._meta.app_label}_{obj._meta.model_name}_delete",
                args=[obj.pk],
            )
        except Exception:
            pass

        return format_html(
            '<a href="{}" title="View / Edit" '
            'style="display:inline-block;padding:4px 8px;background:#2563eb;color:#fff;'
            'border-radius:4px;font-size:11px;text-decoration:none;margin-right:4px;">View / Edit</a>'
            '<a href="{}" title="Delete" '
            'style="display:inline-block;padding:4px 8px;background:#dc2626;color:#fff;'
            'border-radius:4px;font-size:11px;text-decoration:none;">Delete</a>',
            view_url, delete_url,
        )