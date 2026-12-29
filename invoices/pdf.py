from io import BytesIO
from django.conf import settings
from django.template.loader import get_template
from xhtml2pdf import pisa


def render_invoice_pdf(invoice, paper="a5"):
    template_name = (
        "invoices/invoice_pdf_a5.html" if paper == "a5"
        else "invoices/invoice_pdf.html"
    )
    template = get_template(template_name)
    context = {
        "invoice": invoice,
        "lines": invoice.lines.select_related("product").all(),
        "shop_name": getattr(settings, "SHOP_NAME", "Aqua Care Pro"),
        "shop_address": getattr(settings, "SHOP_ADDRESS", ""),
        "shop_phone": getattr(settings, "SHOP_PHONE", ""),
        "shop_pan": getattr(settings, "SHOP_PAN", ""),
    }
    html = template.render(context)
    result = BytesIO()
    pisa.CreatePDF(html, dest=result, encoding="utf-8")
    return result.getvalue()