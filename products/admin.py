import base64
from django.contrib import admin
from django.http import HttpResponse, Http404
from django.template.loader import render_to_string
from django.urls import path
from django.utils.html import format_html
from aqua_care_pro.admin_base import ActionButtonsAdmin

from .models import Product
from .barcode import generate_barcode_image


@admin.register(Product)
class ProductAdmin(ActionButtonsAdmin):
    list_display = (
        "name", "brand", "sku", "category", "price", "stock",
        "is_low_stock", "is_active", "barcode_button",
    )
    list_filter = ("brand", "category", "is_active")
    search_fields = ("name", "sku", "model_number", "barcode", "brand__name")

    def get_search_results(self, request, queryset, search_term):
        qs, use_distinct = super().get_search_results(request, queryset, search_term)
        if "autocomplete" in request.path:
            qs = qs.filter(is_active=True)
        return qs, use_distinct

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                "<int:pk>/barcode/",
                self.admin_site.admin_view(self.view_barcode),
                name="products_product_barcode",
            ),
        ]
        return custom + urls

    def view_barcode(self, request, pk):
        try:
            p = Product.objects.get(pk=pk)
        except Product.DoesNotExist:
            raise Http404
        code = p.barcode or p.sku
        img = generate_barcode_image(code)
        b64 = base64.b64encode(img).decode()
        html = render_to_string(
            "products/barcode_label.html",
            {
                "products": [{
                    "name": p.name,
                    "brand": p.brand,
                    "sku": p.sku,
                    "price": p.price,
                    "barcode_base64": b64,
                }]
            },
        )
        return HttpResponse(html)

    @admin.display(description="Barcode")
    def barcode_button(self, obj):
        url = f"/admin/products/product/{obj.pk}/barcode/"
        return format_html(
            '<a href="{}" target="_blank" '
            'style="display:inline-block;padding:4px 10px;'
            'background:#059669;color:#fff;border-radius:4px;'
            'font-size:12px;text-decoration:none;">Print</a>',
            url,
        )