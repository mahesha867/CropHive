from rest_framework import serializers

from .models import BuyerProfile


class BuyerProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = BuyerProfile
        fields = (
            "id",
            "user",
            "username",
            "buyer_type",
            "organization_name",
            "gstin",
            "district",
            "state",
            "delivery_address",
            "created_at",
        )
        read_only_fields = ("id", "user", "created_at")
