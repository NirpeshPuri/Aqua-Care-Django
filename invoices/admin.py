from django.contrib import admin
from django import forms
from django.conf import settings
from django.http import HttpResponse, Http404
from django.shortcuts import redirect, render
from django.urls import path
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from unfold.admin import ModelAdmin, TabularInline

from products.models import Product
from .models import Invoice, InvoiceLine
from .pdf import render_invoice_pdf


class RoleRestrictedAdmin:
    def get_readonly_fields(self, request, obj=None):
        readonly = list(super().get_readonly_fields(request, obj))
        if (
            not request.user.is_superuser
            and request.user.groups.filter(name="Cashier").exists()
            and "cost_price" not in readonly
        ):
            readonly.append("cost_price")
        return readonly


class InvoiceLineForm(forms.ModelForm):
    class Meta:
        model = InvoiceLine
        fields = "__all__"
        widgets = {
            "serial_number": forms.TextInput(attrs={
                "placeholder": "Scan or type serial number",
                "autocomplete": "off",
            }),
        }


class InvoiceLineInline(TabularInline):
    model = InvoiceLine
    form = InvoiceLineForm
    extra = 0
    fields = (
        "product", "quantity", "unit_price", "discount_amount",
        "tax_rate", "warranty_months", "warranty_type", "is_serialized",
        "serial_number", "line_total",
    )
    readonly_fields = ("line_total",)
    autocomplete_fields = ["product"]


@admin.register(Invoice)
class InvoiceAdmin(RoleRestrictedAdmin, ModelAdmin):
    list_display = (
        "invoice_no", "customer", "status", "total", "paid_amount",
        "issued_at", "print_button", "download_button",
    )
    list_filter = ("status", "payment_method")
    search_fields = ("invoice_no", "customer__name", "customer__phone")
    readonly_fields = (
        "invoice_no", "issued_at", "created_by",
        "customer_name_snapshot", "customer_phone_snapshot",
        "customer_address_snapshot",
        "subtotal", "tax_amount", "total", "paid_amount", "due_amount",
    )
    inlines = [InvoiceLineInline]

    def get_urls(self):
        urls = super().get_urls()
        custom = [
            path(
                "<int:pk>/pdf/",
                self.admin_site.admin_view(self.view_invoice_pdf),
                name="invoices_invoice_pdf",
            ),
            path(
                "<int:pk>/print/",
                self.admin_site.admin_view(self.view_invoice_print),
                name="invoices_invoice_print",
            ),
        ]
        return custom + urls

    def _build_context(self, invoice):
        return {
            "invoice": invoice,
            "lines": invoice.lines.select_related("product").all(),
            "shop_name": getattr(settings, "SHOP_NAME", "Aqua Care Pro"),
            "shop_address": getattr(settings, "SHOP_ADDRESS", ""),
            "shop_phone": getattr(settings, "SHOP_PHONE", ""),
            "shop_pan": getattr(settings, "SHOP_PAN", ""),
        }

    def view_invoice_pdf(self, request, pk):
        try:
            invoice = Invoice.objects.get(pk=pk)
        except Invoice.DoesNotExist:
            raise Http404
        if invoice.status == Invoice.Status.DRAFT:
            self.message_user(request, "Issue the invoice before printing.")
            return redirect("admin:invoices_invoice_changelist")

        paper = request.GET.get("paper", "a5")
        pdf_bytes = render_invoice_pdf(invoice, paper=paper)
        invoice.printed_count += 1
        invoice.save(update_fields=["printed_count"])

        download = request.GET.get("download") == "1"
        disposition = "attachment" if download else "inline"
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = (
            f'{disposition}; filename="{invoice.invoice_no}.pdf"'
        )
        return response

    def view_invoice_print(self, request, pk):
        try:
            invoice = Invoice.objects.get(pk=pk)
        except Invoice.DoesNotExist:
            raise Http404
        if invoice.status == Invoice.Status.DRAFT:
            self.message_user(request, "Issue the invoice before printing.")
            return redirect("admin:invoices_invoice_changelist")
        invoice.printed_count += 1
        invoice.save(update_fields=["printed_count"])
        return render(
            request, "invoices/invoice_print.html", self._build_context(invoice)
        )

    @admin.display(description="Print (A5)")
    def print_button(self, obj):
        if obj.status == Invoice.Status.DRAFT:
            return mark_safe('<span style="color:#999;font-size:11px;">—</span>')
        url = f"/admin/invoices/invoice/{obj.pk}/print/"
        return format_html(
            '<a href="{}" target="_blank" '
            'style="display:inline-block;padding:4px 10px;'
            'background:#2563eb;color:#fff;border-radius:4px;'
            'font-size:12px;text-decoration:none;margin-right:4px;">Print</a>',
            url,
        )

    @admin.display(description="PDF")
    def download_button(self, obj):
        if obj.status == Invoice.Status.DRAFT:
            return mark_safe('<span style="color:#999;font-size:11px;">—</span>')
        url = f"/admin/invoices/invoice/{obj.pk}/pdf/?paper=a5&download=1"
        return format_html(
            '<a href="{}" '
            'style="display:inline-block;padding:4px 10px;'
            'background:#059669;color:#fff;border-radius:4px;'
            'font-size:12px;text-decoration:none;">PDF</a>',
            url,
        )

    def save_model(self, request, obj, form, change):
        if not change:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)

    def has_change_permission(self, request, obj=None):
        if obj and obj.status in (
            Invoice.Status.ISSUED,
            Invoice.Status.PAID,
            Invoice.Status.CANCELLED,
        ):
            return False
        return super().has_change_permission(request, obj)

    def changeform_view(self, request, object_id=None, form_url="", extra_context=None):
        extra_context = extra_context or {}
        extra_context["all_products_json"] = [
            {
                "id": p.id,
                "price": str(p.price),
                "tax_rate": str(p.tax_rate),
                "warranty_months": p.warranty_months,
                "warranty_type": p.warranty_type_default,
                "is_serialized": p.is_serialized,
                "is_service": p.is_service,
                "hsn_code": p.hsn_code,
                "unit": p.unit,
            }
            for p in Product.objects.filter(is_active=True)
        ]
        return super().changeform_view(request, object_id, form_url, extra_context)


@admin.register(InvoiceLine)
class InvoiceLineAdmin(ModelAdmin):
    list_display = ("invoice", "product", "quantity", "unit_price", "serial_number")
    search_fields = ("invoice__invoice_no", "serial_number")