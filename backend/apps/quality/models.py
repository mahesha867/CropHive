from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel
from apps.crops.models import CropCategory, CropListing, QualityGrade


class VerificationOutcome(models.TextChoices):
    PENDING = "PENDING", "Pending"
    VERIFIED = "VERIFIED", "Verified"
    REJECTED = "REJECTED", "Rejected"
    NEEDS_REVIEW = "NEEDS_REVIEW", "Needs Review"


class QualityChecklist(TimeStampedModel):
    """Configurable 5-point quality criteria per crop category."""

    category = models.OneToOneField(
        CropCategory,
        on_delete=models.CASCADE,
        related_name="quality_checklist",
    )
    criteria = models.JSONField(
        default=list,
        help_text="List of 5 quality parameters scored 1-5.",
    )

    def __str__(self) -> str:
        return f"Checklist: {self.category.name}"


class QualityVerification(TimeStampedModel):
    """Human FPO/Admin quality verification record with audit trail."""

    listing = models.ForeignKey(
        CropListing,
        on_delete=models.CASCADE,
        related_name="quality_verifications",
    )
    verifier = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="quality_verifications",
    )
    checklist_scores = models.JSONField(default=dict)
    quality_grade = models.CharField(
        max_length=15,
        choices=QualityGrade.choices,
        default=QualityGrade.B,
    )
    outcome = models.CharField(
        max_length=20,
        choices=VerificationOutcome.choices,
        default=VerificationOutcome.PENDING,
        db_index=True,
    )
    remarks = models.TextField(blank=True)
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Verification #{self.pk} for Listing #{self.listing_id} ({self.outcome})"


class QualityEvidence(TimeStampedModel):
    verification = models.ForeignKey(
        QualityVerification,
        on_delete=models.CASCADE,
        related_name="evidence_items",
    )
    evidence_file = models.ImageField(upload_to="quality_evidence/%Y/%m/")
    caption = models.CharField(max_length=150, blank=True)

    class Meta:
        ordering = ["id"]
