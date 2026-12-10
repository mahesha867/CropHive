from rest_framework import serializers

from .models import Payment, PaymentEvent


class PaymentEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaymentEvent
        fields = ("id", "event_type", "notes", "created_at")


class PaymentSerializer(serializers.ModelSerializer):
    order_number = serializers.CharField(source="order.order_number", read_only=True)
    events = PaymentEventSerializer(many=True, read_only=True)

    class Meta:
        model = Payment
        fields = (
            "id",
            "order",
            "order_number",
            "amount",
            "transaction_reference",
            "idempotency_key",
            "status",
            "provider_mode",
            "is_simulated",
            "events",
            "created_at",
        )
        read_only_fields = (
            "id",
            "amount",
            "transaction_reference",
            "status",
            "provider_mode",
            "is_simulated",
            "created_at",
        )


class InitiatePaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField()
    idempotency_key = serializers.CharField(required=False, allow_blank=True, max_length=64)
