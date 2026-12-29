from django.db import models
from brands.models import Brand
from suppliers.models import Supplier


class Product(models.Model):
    class Category(models.TextChoices):
        PURIFIER = "PURIFIER", "Water Purifier"
        SPARE = "SPARE", "Spare Part"
        FILTER = "FILTER", "Filter / Cartridge"
        SERVICE = "SERVICE", "Service"

    class Unit(models.TextChoices):
        PCS = "PCS", "Piece"
        SET = "SET", "Set"
        BOX = "BOX", "Box"
        LTR = "LTR", "Litre"

    class WarrantyType(models.TextChoices):
        MANUFACTURER = "MANUFACTURER", "Manufacturer"
        SHOP = "SHOP", "Shop"
        NONE = "NONE", "No Warranty"

    name = models.CharField(max_length=200)
    brand = models.ForeignKey(
        Brand, on_delete=models.PROTECT, related_name="products",
        help_text="e.g. Aquaguard, Kent, Pureit"
    )
    model_number = models.CharField(max_length=100, blank=True)
    sku = models.CharField(max_length=64, unique=True)
    barcode = models.CharField(max_length=64, blank=True, db_index=True)
    hsn_code = models.CharField(max_length=16, blank=True)
    category = models.CharField(
        max_length=16, choices=Category.choices, default=Category.PURIFIER
    )
    unit = models.CharField(max_length=8, choices=Unit.choices, default=Unit.PCS)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="products/", blank=True, null=True)
    supplier = models.ForeignKey(
        Supplier, on_delete=models.SET_NULL, null=True, blank=True, related_name="products"
    )
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    tax_rate = models.DecimalField(
        max_digits=5, decimal_places=2, default=13.00,
        help_text="VAT percentage, e.g. 13.00 for 13%"
    )
    stock = models.IntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)
    is_serialized = models.BooleanField(
        default=True, help_text="True if each unit has a unique serial number"
    )
    warranty_months = models.PositiveIntegerField(default=12)
    warranty_type_default = models.CharField(
        max_length=16, choices=WarrantyType.choices, default=WarrantyType.MANUFACTURER
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.brand.name} {self.name} [{self.sku}]"

    @property
    def is_service(self):
        return self.category == self.Category.SERVICE

    @property
    def is_low_stock(self):
        return self.stock <= self.low_stock_threshold