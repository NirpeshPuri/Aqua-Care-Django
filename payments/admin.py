from django.contrib import admin
from aqua_care_pro.admin_base import ActionButtonsAdmin
from .models import Payment


@admin.register(Payment)
class PaymentAdmin(ActionButtonsAdmin):
    list_display = ("invoice", "amount", "method", "payment_date", "received_by")
    list_filter = ("method", "payment_date")
    search_fields = ("invoice__invoice_no", "reference_no")

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)
        invoice_id = request.GET.get("invoice")
        if invoice_id:
            initial["invoice"] = invoice_id
        return initial