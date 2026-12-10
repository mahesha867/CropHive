from rest_framework import serializers

from .models import CreditApplication, StorageFacility, StorageReservation


class StorageFacilitySerializer(serializers.ModelSerializer):
    class Meta:
        model = StorageFacility
        fields = (
            "id",
            "name",
            "district",
            "state",
            "supported_crops",
            "total_capacity_kg",
            "available_capacity_kg",
            "temperature_range_c",
            "charge_per_kg_per_day",
            "is_demo_partner",
        )


class StorageReservationSerializer(serializers.ModelSerializer):
    facility_name = serializers.CharField(source="facility.name", read_only=True)

    class Meta:
        model = StorageReservation
        fields = (
            "id",
            "facility",
            "facility_name",
            "farmer",
            "crop_name",
            "quantity_kg",
            "start_date",
            "end_date",
            "status",
            "created_at",
        )
        read_only_fields = ("id", "farmer", "status", "created_at")


class CreditApplicationSerializer(serializers.ModelSerializer):
    farmer_username = serializers.CharField(source="farmer.user.username", read_only=True)

    class Meta:
        model = CreditApplication
        fields = (
            "id",
            "farmer",
            "farmer_username",
            "requested_amount",
            "purpose",
            "provider_name",
            "status",
            "provider_reference",
            "is_simulated",
            "created_at",
        )
        read_only_fields = (
            "id",
            "farmer",
            "provider_name",
            "status",
            "provider_reference",
            "is_simulated",
            "created_at",
        )
