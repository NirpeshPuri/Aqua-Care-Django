from django.db import models


class Customer(models.Model):
    class CustomerType(models.TextChoices):
        RETAIL = "RETAIL", "Retail"
        DEALER = "DEALER", "Dealer"
        CORPORATE = "CORPORATE", "Corporate"

    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20, db_index=True)   # NOT unique — shared phones happen
    alternate_phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    district = models.CharField(max_length=100, blank=True)
    customer_type = models.CharField(
        max_length=16, choices=CustomerType.choices, default=CustomerType.RETAIL
    )
    id_number = models.CharField(max_length=64, blank=True, help_text="Citizenship / PAN / Reg.")
    warranty_card_no = models.CharField(max_length=64, blank=True)
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(fields=["name", "phone"], name="uniq_customer_name_phone"),
        ]

    def __str__(self):
        return f"{self.name} ({self.phone})"