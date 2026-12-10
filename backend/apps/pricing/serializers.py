from decimal import Decimal

from rest_framework import serializers

from apps.crops.models import Crop, MeasurementUnit, QualityGrade


class PriceAdvisoryRequestSerializer(serializers.Serializer):
    crop = serializers.PrimaryKeyRelatedField(queryset=Crop.objects.all())
    quality_grade = serializers.ChoiceField(
        choices=QualityGrade.choices, default=QualityGrade.B
    )
    unit = serializers.ChoiceField(
        choices=MeasurementUnit.choices, default=MeasurementUnit.KG
    )
    state = serializers.CharField(required=False, allow_blank=True, default="")
    distance_km = serializers.DecimalField(
        max_digits=7,
        decimal_places=2,
        min_value=Decimal("0.00"),
        default=Decimal("50.00"),
    )
