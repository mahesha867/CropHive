from rest_framework import serializers

from .models import FPO, FarmerProfile, FpoMembership


class FPOSerializer(serializers.ModelSerializer):
    manager_username = serializers.CharField(source="manager.username", read_only=True)

    class Meta:
        model = FPO
        fields = (
            "id",
            "name",
            "registration_number",
            "manager",
            "manager_username",
            "district",
            "state",
            "contact_phone",
            "is_verified",
            "created_at",
        )
        read_only_fields = ("id", "manager", "is_verified", "created_at")


class FarmerProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = FarmerProfile
        fields = (
            "id",
            "user",
            "username",
            "village",
            "district",
            "state",
            "pincode",
            "farm_size_acres",
            "location_consent",
            "latitude",
            "longitude",
            "verification_status",
            "created_at",
        )
        read_only_fields = ("id", "user", "verification_status", "created_at")

    def validate(self, attrs):
        consent = attrs.get(
            "location_consent",
            getattr(self.instance, "location_consent", False),
        )
        lat = attrs.get("latitude")
        lon = attrs.get("longitude")
        if not consent and (lat is not None or lon is not None):
            raise serializers.ValidationError(
                "Location coordinates cannot be stored without location_consent=True."
            )
        if not consent:
            attrs["latitude"] = None
            attrs["longitude"] = None
        return attrs


class FpoMembershipSerializer(serializers.ModelSerializer):
    farmer_username = serializers.CharField(source="farmer.user.username", read_only=True)
    fpo_name = serializers.CharField(source="fpo.name", read_only=True)

    class Meta:
        model = FpoMembership
        fields = (
            "id",
            "farmer",
            "farmer_username",
            "fpo",
            "fpo_name",
            "status",
            "verified_by",
            "verified_at",
            "created_at",
        )
        read_only_fields = ("id", "farmer", "status", "verified_by", "verified_at", "created_at")


class FpoMembershipVerifySerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["VERIFIED", "REJECTED"])
