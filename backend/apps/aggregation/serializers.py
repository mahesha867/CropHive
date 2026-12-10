from decimal import Decimal

from rest_framework import serializers

from .models import Aggregation, AggregationContribution


class AggregationContributionSerializer(serializers.ModelSerializer):
    farmer_username = serializers.CharField(source="farmer.user.username", read_only=True)
    listing_price = serializers.DecimalField(
        source="listing.expected_price_per_unit",
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = AggregationContribution
        fields = (
            "id",
            "aggregation",
            "listing",
            "farmer",
            "farmer_username",
            "listing_price",
            "quantity_contributed",
            "created_at",
        )
        read_only_fields = ("id", "aggregation", "farmer", "created_at")


class AggregationSerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source="crop.name", read_only=True)
    fpo_name = serializers.CharField(source="fpo.name", read_only=True)
    contributions = AggregationContributionSerializer(many=True, read_only=True)

    class Meta:
        model = Aggregation
        fields = (
            "id",
            "title",
            "fpo",
            "fpo_name",
            "buyer",
            "crop",
            "crop_name",
            "quality_grade",
            "unit",
            "target_quantity",
            "combined_quantity",
            "destination_district",
            "destination_state",
            "delivery_window_end",
            "status",
            "contributions",
            "created_at",
        )
        read_only_fields = ("id", "combined_quantity", "status", "created_at")


class ContributeListingSerializer(serializers.Serializer):
    listing_id = serializers.IntegerField()
    quantity_contributed = serializers.DecimalField(
        max_digits=12, decimal_places=2, min_value=Decimal("0.01")
    )
