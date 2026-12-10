from decimal import Decimal

from rest_framework import serializers

from .models import Order, OrderEvent, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source="listing.crop.name", read_only=True)
    unit = serializers.CharField(source="listing.unit", read_only=True)
    farmer_username = serializers.CharField(source="farmer.user.username", read_only=True)

    class Meta:
        model = OrderItem
        fields = (
            "id",
            "listing",
            "crop_name",
            "unit",
            "farmer",
            "farmer_username",
            "quantity",
            "unit_price",
            "line_total",
        )


class OrderEventSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True)

    class Meta:
        model = OrderEvent
        fields = ("id", "actor_username", "from_status", "to_status", "notes", "created_at")


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    events = OrderEventSerializer(many=True, read_only=True)
    buyer_username = serializers.CharField(source="buyer.user.username", read_only=True)

    class Meta:
        model = Order
        fields = (
            "id",
            "order_number",
            "buyer",
            "buyer_username",
            "status",
            "total_amount",
            "delivery_address",
            "delivery_district",
            "delivery_state",
            "idempotency_key",
            "items",
            "events",
            "created_at",
        )


class CreateOrderItemInputSerializer(serializers.Serializer):
    listing_id = serializers.IntegerField()
    quantity = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=Decimal("0.01"))


class CreateOrderSerializer(serializers.Serializer):
    items = CreateOrderItemInputSerializer(many=True, min_length=1)
    delivery_address = serializers.CharField(required=False, allow_blank=True)
    delivery_district = serializers.CharField(required=False, allow_blank=True)
    delivery_state = serializers.CharField(required=False, allow_blank=True)
    idempotency_key = serializers.CharField(required=False, allow_blank=True, max_length=64)


class OrderTransitionSerializer(serializers.Serializer):
    to_status = serializers.CharField(max_length=25)
    notes = serializers.CharField(required=False, allow_blank=True, default="")
