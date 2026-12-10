from rest_framework import serializers

from .models import (
    DeliveryConfirmation,
    Shipment,
    ShipmentStop,
    TransporterProfile,
    Vehicle,
)


class TransporterProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = TransporterProfile
        fields = (
            "id",
            "user",
            "username",
            "company_name",
            "license_number",
            "base_district",
            "base_state",
            "is_available",
            "created_at",
        )
        read_only_fields = ("id", "user", "created_at")


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = (
            "id",
            "transporter",
            "registration_number",
            "vehicle_type",
            "capacity_kg",
            "is_refrigerated",
            "is_active",
        )
        read_only_fields = ("id", "transporter")


class ShipmentStopSerializer(serializers.ModelSerializer):
    class Meta:
        model = ShipmentStop
        fields = (
            "id",
            "order",
            "stop_type",
            "sequence",
            "location_label",
            "latitude",
            "longitude",
            "completed_at",
        )


class DeliveryConfirmationSerializer(serializers.ModelSerializer):
    confirmed_by_username = serializers.CharField(
        source="confirmed_by.username", read_only=True
    )

    class Meta:
        model = DeliveryConfirmation
        fields = (
            "id",
            "shipment",
            "confirmed_by",
            "confirmed_by_username",
            "receiver_name",
            "delivered_at",
            "notes",
        )
        read_only_fields = ("id", "shipment", "confirmed_by")


class ShipmentSerializer(serializers.ModelSerializer):
    stops = ShipmentStopSerializer(many=True, read_only=True)
    delivery_confirmation = DeliveryConfirmationSerializer(read_only=True)
    vehicle_reg = serializers.CharField(
        source="vehicle.registration_number", read_only=True
    )

    class Meta:
        model = Shipment
        fields = (
            "id",
            "transporter",
            "vehicle",
            "vehicle_reg",
            "orders",
            "total_load_kg",
            "status",
            "route_method",
            "estimated_distance_km",
            "estimated_duration_hours",
            "stops",
            "delivery_confirmation",
            "created_at",
        )


class CreateShipmentSerializer(serializers.Serializer):
    order_ids = serializers.ListField(
        child=serializers.IntegerField(), min_length=1
    )
    transporter_id = serializers.IntegerField(required=False, allow_null=True)
    vehicle_id = serializers.IntegerField(required=False, allow_null=True)
    destination_lat = serializers.DecimalField(
        max_digits=9, decimal_places=6, required=False, allow_null=True
    )
    destination_lon = serializers.DecimalField(
        max_digits=9, decimal_places=6, required=False, allow_null=True
    )


class ShipmentStatusUpdateSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["PICKED_UP", "IN_TRANSIT"])


class ConfirmDeliveryInputSerializer(serializers.Serializer):
    receiver_name = serializers.CharField(max_length=120)
    notes = serializers.CharField(required=False, allow_blank=True, default="")
