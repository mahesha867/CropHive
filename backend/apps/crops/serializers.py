from io import BytesIO

from PIL import Image
from rest_framework import serializers

from apps.core.geo import haversine_km

from .models import (
    Crop,
    CropCategory,
    CropListing,
    ListingImage,
    ListingStatus,
    PriceReference,
)

MAX_IMAGE_SIZE_BYTES = 5 * 1024 * 1024
ALLOWED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP"}


class CropCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = CropCategory
        fields = ("id", "name", "slug", "description")


class CropSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Crop
        fields = ("id", "category", "category_name", "name", "default_unit", "has_msp")


class PriceReferenceSerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source="crop.name", read_only=True)

    class Meta:
        model = PriceReference
        fields = (
            "id",
            "crop",
            "crop_name",
            "market_name",
            "district",
            "state",
            "unit",
            "min_price",
            "max_price",
            "modal_price",
            "msp_price",
            "source",
            "recorded_at",
            "is_simulated",
        )


class ListingImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ListingImage
        fields = ("id", "listing", "image", "caption", "created_at")
        read_only_fields = ("id", "listing", "created_at")

    def validate_image(self, file_obj):
        if file_obj.size > MAX_IMAGE_SIZE_BYTES:
            raise serializers.ValidationError("Image size must not exceed 5 MB.")
        try:
            raw = file_obj.read()
            img = Image.open(BytesIO(raw))
            img.verify()
            if img.format not in ALLOWED_IMAGE_FORMATS:
                raise serializers.ValidationError(
                    "Unsupported image format. Allowed: JPEG, PNG, WEBP."
                )
            file_obj.seek(0)
        except serializers.ValidationError:
            raise
        except Exception as exc:
            raise serializers.ValidationError("Invalid image file.") from exc
        return file_obj


class CropListingSerializer(serializers.ModelSerializer):
    crop_name = serializers.CharField(source="crop.name", read_only=True)
    category_name = serializers.CharField(source="crop.category.name", read_only=True)
    farmer_username = serializers.CharField(source="farmer.user.username", read_only=True)
    farmer_verified = serializers.CharField(source="farmer.verification_status", read_only=True)
    images = ListingImageSerializer(many=True, read_only=True)
    distance_km = serializers.SerializerMethodField()
    reference_price = serializers.SerializerMethodField()

    class Meta:
        model = CropListing
        fields = (
            "id",
            "farmer",
            "farmer_username",
            "farmer_verified",
            "crop",
            "crop_name",
            "category_name",
            "variety",
            "quantity_total",
            "quantity_available",
            "unit",
            "expected_price_per_unit",
            "recommended_price_per_unit",
            "harvest_date",
            "available_from",
            "district",
            "state",
            "latitude",
            "longitude",
            "quality_grade",
            "status",
            "description",
            "images",
            "distance_km",
            "reference_price",
            "created_at",
        )
        read_only_fields = (
            "id",
            "farmer",
            "quantity_available",
            "recommended_price_per_unit",
            "status",
            "created_at",
        )

    def get_distance_km(self, obj):
        request = self.context.get("request")
        if not request or obj.latitude is None or obj.longitude is None:
            return None
        lat = request.query_params.get("lat")
        lon = request.query_params.get("lon")
        if lat is None or lon is None:
            return None
        try:
            return haversine_km(lat, lon, obj.latitude, obj.longitude)
        except (TypeError, ValueError):
            return None

    def get_reference_price(self, obj):
        ref = (
            PriceReference.objects.filter(crop=obj.crop, state__iexact=obj.state)
            .order_by("-recorded_at")
            .first()
            or PriceReference.objects.filter(crop=obj.crop).order_by("-recorded_at").first()
        )
        if not ref:
            return None
        return {
            "market_name": ref.market_name,
            "modal_price": str(ref.modal_price),
            "msp_price": str(ref.msp_price) if ref.msp_price is not None else None,
            "unit": ref.unit,
            "source": ref.source,
            "recorded_at": ref.recorded_at.isoformat(),
            "is_simulated": ref.is_simulated,
        }

    def validate(self, attrs):
        harvest = attrs.get("harvest_date", getattr(self.instance, "harvest_date", None))
        avail = attrs.get("available_from", getattr(self.instance, "available_from", None))
        if harvest and avail and avail < harvest:
            raise serializers.ValidationError(
                "available_from cannot be earlier than harvest_date."
            )
        return attrs

    def create(self, validated_data):
        validated_data["quantity_available"] = validated_data["quantity_total"]
        validated_data["status"] = ListingStatus.DRAFT
        return super().create(validated_data)
