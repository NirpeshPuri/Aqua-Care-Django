
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from brands.models import Brand
from suppliers.models import Supplier
from products.models import Product
from customers.models import Customer
from invoices.models import Invoice, InvoiceLine
from payments.models import Payment
from warranties.models import Warranty
from services.models import ServiceOrder, ServicePart
from returns.models import ProductReturn, ServiceReturn


class Command(BaseCommand):
    help = "Insert AquaCare Pro sample data into MySQL database"

    @transaction.atomic
    def handle(self, *args, **kwargs):

        # Prevent duplicate insertion
        if Product.objects.filter(sku="AQUA-RO-001").exists():
            raise CommandError(
                "Sample data already exists. No records were inserted."
            )

        today = date.today()

        # ==================================
        # 1. BRANDS
        # ==================================

        brand1 = Brand.objects.create(
            name="Aquaguard",
            description="Water purification systems"
        )

        brand2 = Brand.objects.create(
            name="Kent",
            description="RO and UV water purifiers"
        )

        brand3 = Brand.objects.create(
            name="Livpure",
            description="Water purification products"
        )

        # ==================================
        # 2. SUPPLIERS
        # ==================================

        supplier1 = Supplier.objects.create(
            name="Himalayan Water Solutions",
            contact_person="Ram Sharma",
            phone="9800000001",
            email="himalayan@example.com",
            address="New Road",
            city="Kathmandu",
            pan_number="123456789"
        )

        supplier2 = Supplier.objects.create(
            name="Nepal Aqua Traders",
            contact_person="Sita Thapa",
            phone="9800000002",
            email="aqua@example.com",
            address="Putalisadak",
            city="Kathmandu"
        )

        # ==================================
        # 3. PRODUCTS
        # ==================================

        product1 = Product.objects.create(
            name="RO Water Purifier",
            brand=brand1,
            model_number="RO-2026",
            sku="AQUA-RO-001",
            hsn_code="842121",
            category=Product.Category.PURIFIER,
            unit=Product.Unit.PCS,
            supplier=supplier1,
            cost_price=Decimal("18000.00"),
            price=Decimal("25000.00"),
            tax_rate=Decimal("13.00"),
            stock=9,
            low_stock_threshold=5,
            is_serialized=True,
            warranty_months=12
        )

        product2 = Product.objects.create(
            name="UV Water Purifier",
            brand=brand2,
            model_number="UV-2026",
            sku="KENT-UV-001",
            category=Product.Category.PURIFIER,
            unit=Product.Unit.PCS,
            supplier=supplier2,
            cost_price=Decimal("12000.00"),
            price=Decimal("18000.00"),
            stock=5,
            warranty_months=12
        )

        product3 = Product.objects.create(
            name="RO Sediment Filter",
            brand=brand1,
            model_number="SF-001",
            sku="AQUA-FILTER-001",
            category=Product.Category.FILTER,
            unit=Product.Unit.PCS,
            supplier=supplier1,
            cost_price=Decimal("300.00"),
            price=Decimal("500.00"),
            stock=20,
            is_serialized=False,
            warranty_months=0,
            warranty_type_default=Product.WarrantyType.NONE
        )

        # ==================================
        # 4. CUSTOMERS
        # ==================================

        customer1 = Customer.objects.create(
            name="Ram Bahadur Sharma",
            phone="9812345678",
            alternate_phone="9801234567",
            email="ram@example.com",
            address="Baneshwor",
            city="Kathmandu",
            district="Kathmandu",
            customer_type=Customer.CustomerType.RETAIL,
            id_number="123456789",
            is_active=True
        )

        customer2 = Customer.objects.create(
            name="ABC Corporate Office",
            phone="9812345679",
            email="abc@example.com",
            address="Lalitpur",
            city="Lalitpur",
            district="Lalitpur",
            customer_type=Customer.CustomerType.CORPORATE
        )

        # ==================================
        # 5. INVENTORY
        # ==================================

        # Product signals automatically create
        # stock movements. No manual insertion needed.

        # ==================================
        # 6. INVOICES
        # ==================================

        invoice1 = Invoice.objects.create(
            invoice_date=today,
            fiscal_year="2083/84",
            customer=customer1,
            delivery_address="Baneshwor, Kathmandu",
            status=Invoice.Status.PAID,
            payment_method=Invoice.PaymentMethod.CASH,
            currency=Invoice.Currency.NPR,
            is_tax_invoice=True,
            subtotal=Decimal("25000.00"),
            discount_amount=Decimal("0.00"),
            tax_amount=Decimal("3250.00"),
            total=Decimal("28250.00"),
            paid_amount=Decimal("10000.00"),
            due_amount=Decimal("18250.00"),
            notes="RO purifier sale"
        )

        invoice_line1 = InvoiceLine.objects.create(
            invoice=invoice1,
            product=product1,
            quantity=1,
            unit_price=Decimal("25000.00"),
            discount_amount=Decimal("0.00"),
            tax_rate=Decimal("13.00"),
            tax_amount=Decimal("3250.00"),
            warranty_months=12,
            warranty_type="MANUFACTURER",
            is_serialized=True,
            serial_number="AQ-2026-00001",
            line_total=Decimal("28250.00")
        )

        # ==================================
        # 7. PAYMENTS
        # ==================================

        Payment.objects.create(
            invoice=invoice1,
            amount=Decimal("10000.00"),
            method=Payment.Method.CASH,
            payment_date=today,
            notes="Advance payment"
        )

        # ==================================
        # 8. WARRANTIES
        # ==================================

        warranty1 = Warranty.objects.create(
            invoice_line=invoice_line1,
            customer=customer1,
            product=product1,
            serial_number="AQ-2026-00001",
            warranty_card_no="WC-2026-001",
            warranty_type=Warranty.WarrantyType.MANUFACTURER,
            start_date=today,
            end_date=today + timedelta(days=365),
            status=Warranty.Status.ACTIVE
        )

        # ==================================
        # 9. SERVICES
        # ==================================

        service1 = ServiceOrder.objects.create(
            customer=customer1,
            product=product1,
            serial_number="AQ-2026-00001",
            warranty=warranty1,
            is_under_warranty=True,
            service_type=ServiceOrder.ServiceType.INSTALLATION,
            status=ServiceOrder.Status.COMPLETED,
            reported_issue="New purifier installation",
            resolution="Installation completed successfully",
            scheduled_date=today,
            completed_at=None,
            billable=False,
            service_charge=Decimal("0.00"),
            travel_charge=Decimal("0.00"),
            parts_charge=Decimal("0.00")
        )

        ServicePart.objects.create(
            service_order=service1,
            product=product3,
            quantity=1,
            unit_price=Decimal("500.00"),
            is_billable=False,
            notes="Filter used during installation"
        )

        # ==================================
        # 10. PRODUCT RETURNS
        # ==================================

        ProductReturn.objects.create(
            return_date=today,
            invoice_line=invoice_line1,
            customer=customer1,
            product=product1,
            serial_number="AQ-2026-00001",
            quantity_returned=1,
            return_type=ProductReturn.ReturnType.REFUND,
            reason="Customer reported a product issue",
            inspection_notes="Awaiting product inspection",
            status=ProductReturn.Status.PENDING,
            refund_amount=Decimal("0.00"),
            restocked=False
        )

        # ==================================
        # 11. SERVICE RETURNS
        # ==================================

        ServiceReturn.objects.create(
            return_date=today,
            service_order=service1,
            customer=customer1,
            reason="Customer requested service cancellation",
            status=ServiceReturn.Status.PENDING,
            refund_amount=Decimal("0.00"),
            notes="Awaiting approval"
        )

        self.stdout.write(
            self.style.SUCCESS(
                "Successfully inserted AquaCare Pro sample data!"
            )
        )
