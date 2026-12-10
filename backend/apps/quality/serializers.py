from rest_framework import serializers

from apps.crops.serializers import ListingImageSerializer

from .models import QualityChecklist, QualityEvidence, QualityVerification


class QualityChecklistSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = QualityChecklist
        fields = ("id", "category", "category_name", "criteria")


class QualityEvidenceSerializer(serializers.ModelSerializer):
    class Meta:
        model = QualityEvidence
        fields = ("id", "verification", "evidence_file", "caption", "created_at")
        read_only_fields = ("id", "verification", "created_at")

    def validate_evidence_file(self, file_obj):
        # Reuse the same safe image validation (JPEG/PNG/WEBP, <=5MB)
        return ListingImageSerializer().validate_image(file_obj)


class QualityVerificationSerializer(serializers.ModelSerializer):
    verifier_username = serializers.CharField(source="verifier.username", read_only=True)
    crop_name = serializers.CharField(source="listing.crop.name", read_only=True)
    evidence_items = QualityEvidenceSerializer(many=True, read_only=True)

    class Meta:
        model = QualityVerification
        fields = (
            "id",
            "listing",
            "crop_name",
            "verifier",
            "verifier_username",
            "checklist_scores",
            "quality_grade",
            "outcome",
            "remarks",
            "verified_at",
            "evidence_items",
            "created_at",
        )
        read_only_fields = ("id", "verifier", "verified_at", "created_at")

    def validate_checklist_scores(self, value):
        if not isinstance(value, dict) or len(value) < 1:
            raise serializers.ValidationError("Provide checklist_scores as a non-empty object.")
        for key, score in value.items():
            if not isinstance(score, (int, float)) or not (1 <= score <= 5):
                raise serializers.ValidationError(
                    f"Checklist score for '{key}' must be between 1 and 5."
                )
        return value
