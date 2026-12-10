from django.db import models

from apps.core.models import TimeStampedModel
from apps.crops.models import Crop, MeasurementUnit, QualityGrade


class PriceRecommendation(TimeStampedModel):
    """Persisted advisory price calculation record."""

    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name="recommendations")
    quality_grade = models.CharField(max_length=15, choices=QualityGrade.choices)
    unit = models.CharField(max_length=20, choices=MeasurementUnit.choices)
    state = models.CharField(max_length=100, blank=True)
    distance_km = models.DecimalField(max_digits=7, decimal_places=2)
    reference_mandi_price = models.DecimalField(max_digits=10, decimal_places=2)
    msp_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    estimated_transport_cost = models.DecimalField(max_digits=10, decimal_places=2)
    estimated_operational_deductions = models.DecimalField(max_digits=10, decimal_places=2)
    recommended_farmer_floor_price = models.DecimalField(max_digits=10, decimal_places=2)
    suggested_buyer_min_price = models.DecimalField(max_digits=10, decimal_places=2)
    suggested_buyer_max_price = models.DecimalField(max_digits=10, decimal_places=2)
    source = models.CharField(max_length=150)
    is_simulated = models.BooleanField(default=True)
    explanation = models.TextField()

    class Meta:
        ordering = ["-created_at"]
