from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.buyers.models import BuyerProfile
from apps.core.models import TimeStampedModel
from apps.crops.models import Crop, CropListing, MeasurementUnit, QualityGrade
from apps.farmers.models import FPO, FarmerProfile


class AggregationStatus(models.TextChoices):
    OPEN = "OPEN", "Open for Contributions"
    READY_FOR_REVIEW = "READY_FOR_REVIEW", "Ready for FPO Review"
    APPROVED = "APPROVED", "Approved"
    FULFILLED = "FULFILLED", "Fulfilled into Bulk Order"
    CANCELLED = "CANCELLED", "Cancelled"


class Aggregation(TimeStampedModel):
    title = models.CharField(max_length=150)
    fpo = models.ForeignKey(
        FPO, on_delete=models.SET_NULL, null=True, blank=True, related_name="aggregations"
    )
    buyer = models.ForeignKey(
        BuyerProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="aggregations",
    )
    crop = models.ForeignKey(Crop, on_delete=models.PROTECT, related_name="aggregations")
    quality_grade = models.CharField(
        max_length=15, choices=QualityGrade.choices, default=QualityGrade.A
    )
    unit = models.CharField(
        max_length=20, choices=MeasurementUnit.choices, default=MeasurementUnit.KG
    )
    target_quantity = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    combined_quantity = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    destination_district = models.CharField(max_length=100)
    destination_state = models.CharField(max_length=100)
    delivery_window_end = models.DateField()
    status = models.CharField(
        max_length=25,
        choices=AggregationStatus.choices,
        default=AggregationStatus.OPEN,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.combined_quantity}/{self.target_quantity} {self.unit})"


class AggregationContribution(TimeStampedModel):
    aggregation = models.ForeignKey(
        Aggregation, on_delete=models.CASCADE, related_name="contributions"
    )
    listing = models.ForeignKey(
        CropListing, on_delete=models.PROTECT, related_name="aggregation_contributions"
    )
    farmer = models.ForeignKey(
        FarmerProfile, on_delete=models.PROTECT, related_name="aggregation_contributions"
    )
    quantity_contributed = models.DecimalField(
        max_digits=12, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["aggregation", "listing"],
                name="unique_listing_per_aggregation",
            )
        ]
