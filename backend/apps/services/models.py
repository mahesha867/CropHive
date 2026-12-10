from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.core.models import TimeStampedModel
from apps.farmers.models import FarmerProfile


class StorageReservationStatus(models.TextChoices):
    REQUESTED = "REQUESTED", "Requested"
    ACTIVE = "ACTIVE", "Active"
    EXITED = "EXITED", "Exited"
    CANCELLED = "CANCELLED", "Cancelled"


class CreditStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    SUBMITTED = "SUBMITTED", "Submitted"
    UNDER_REVIEW = "UNDER_REVIEW", "Under Review"
    APPROVED = "APPROVED", "Approved"
    REJECTED = "REJECTED", "Rejected"
    DISBURSED = "DISBURSED", "Disbursed"


class StorageFacility(TimeStampedModel):
    name = models.CharField(max_length=150)
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    supported_crops = models.CharField(max_length=250)
    total_capacity_kg = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("1.00"))]
    )
    available_capacity_kg = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.00"))]
    )
    temperature_range_c = models.CharField(max_length=40, default="2°C to 8°C")
    charge_per_kg_per_day = models.DecimalField(max_digits=6, decimal_places=2)
    is_demo_partner = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]


class StorageReservation(TimeStampedModel):
    facility = models.ForeignKey(
        StorageFacility, on_delete=models.CASCADE, related_name="reservations"
    )
    farmer = models.ForeignKey(
        FarmerProfile, on_delete=models.CASCADE, related_name="storage_reservations"
    )
    crop_name = models.CharField(max_length=100)
    quantity_kg = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("1.00"))]
    )
    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=20,
        choices=StorageReservationStatus.choices,
        default=StorageReservationStatus.ACTIVE,
    )

    class Meta:
        ordering = ["-created_at"]


class CreditApplication(TimeStampedModel):
    """Future-ready micro-credit workflow (SIMULATED partner status)."""

    farmer = models.ForeignKey(
        FarmerProfile, on_delete=models.CASCADE, related_name="credit_applications"
    )
    requested_amount = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("500.00"))]
    )
    purpose = models.CharField(max_length=200)
    provider_name = models.CharField(
        max_length=120, default="Simulated NABARD/NBFC Partner"
    )
    status = models.CharField(
        max_length=20,
        choices=CreditStatus.choices,
        default=CreditStatus.DRAFT,
        db_index=True,
    )
    provider_reference = models.CharField(max_length=80, blank=True)
    is_simulated = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]
