from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.core.models import TimeStampedModel


class VerificationStatus(models.TextChoices):
    PENDING = "PENDING", "Pending"
    VERIFIED = "VERIFIED", "Verified"
    REJECTED = "REJECTED", "Rejected"


class FPO(TimeStampedModel):
    """Farmer Producer Organization."""

    name = models.CharField(max_length=150)
    registration_number = models.CharField(max_length=80, unique=True)
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="managed_fpos",
    )
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    contact_phone = models.CharField(max_length=20)
    is_verified = models.BooleanField(default=False)

    class Meta:
        verbose_name = "FPO"
        verbose_name_plural = "FPOs"
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.district}, {self.state})"


class FarmerProfile(TimeStampedModel):
    """Farmer profile with consented location coordinates."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="farmer_profile",
    )
    village = models.CharField(max_length=120)
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    pincode = models.CharField(max_length=10, blank=True)
    farm_size_acres = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=Decimal("1.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    location_consent = models.BooleanField(default=False)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(farm_size_acres__gte=Decimal("0.00")),
                name="farmer_farm_size_non_negative",
            )
        ]

    def __str__(self) -> str:
        return f"{self.user.username} — {self.village}, {self.district}"


class FpoMembership(TimeStampedModel):
    """Links a farmer to an FPO with verification status."""

    farmer = models.ForeignKey(
        FarmerProfile,
        on_delete=models.CASCADE,
        related_name="fpo_memberships",
    )
    fpo = models.ForeignKey(
        FPO,
        on_delete=models.CASCADE,
        related_name="memberships",
    )
    status = models.CharField(
        max_length=20,
        choices=VerificationStatus.choices,
        default=VerificationStatus.PENDING,
        db_index=True,
    )
    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_fpo_memberships",
    )
    verified_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["farmer", "fpo"],
                name="unique_farmer_fpo_membership",
            )
        ]

    def __str__(self) -> str:
        return f"{self.farmer.user.username} -> {self.fpo.name} ({self.status})"
