from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from apps.core.models import TimeStampedModel
from apps.farmers.models import FarmerProfile


class MeasurementUnit(models.TextChoices):
    KG = "kg", "Kilogram (kg)"
    QUINTAL = "quintal", "Quintal (100 kg)"
    TON = "ton", "Metric Ton (1000 kg)"


class QualityGrade(models.TextChoices):
    A = "A", "Grade A (Premium)"
    B = "B", "Grade B (Standard)"
    C = "C", "Grade C (Fair)"
    UNGRADED = "UNGRADED", "Ungraded"


class ListingStatus(models.TextChoices):
    DRAFT = "DRAFT", "Draft"
    PENDING_VERIFICATION = "PENDING_VERIFICATION", "Pending Verification"
    ACTIVE = "ACTIVE", "Active"
    PARTIALLY_SOLD = "PARTIALLY_SOLD", "Partially Sold"
    SOLD = "SOLD", "Sold"
    EXPIRED = "EXPIRED", "Expired"
    CANCELLED = "CANCELLED", "Cancelled"


class CropCategory(TimeStampedModel):
    name = models.CharField(max_length=80, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        verbose_name_plural = "Crop Categories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Crop(TimeStampedModel):
    category = models.ForeignKey(
        CropCategory,
        on_delete=models.PROTECT,
        related_name="crops",
    )
    name = models.CharField(max_length=100, unique=True)
    default_unit = models.CharField(
        max_length=20,
        choices=MeasurementUnit.choices,
        default=MeasurementUnit.KG,
    )
    has_msp = models.BooleanField(default=False)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class PriceReference(TimeStampedModel):
    """Reference mandi & MSP data (explicitly marked if simulated)."""

    crop = models.ForeignKey(
        Crop,
        on_delete=models.CASCADE,
        related_name="price_references",
    )
    market_name = models.CharField(max_length=120)
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    unit = models.CharField(
        max_length=20,
        choices=MeasurementUnit.choices,
        default=MeasurementUnit.QUINTAL,
    )
    min_price = models.DecimalField(max_digits=10, decimal_places=2)
    max_price = models.DecimalField(max_digits=10, decimal_places=2)
    modal_price = models.DecimalField(max_digits=10, decimal_places=2)
    msp_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    source = models.CharField(max_length=120, default="Agmarknet Reference Dataset (Simulated)")
    recorded_at = models.DateTimeField()
    is_simulated = models.BooleanField(default=True)

    class Meta:
        ordering = ["-recorded_at"]

    def __str__(self) -> str:
        return f"{self.crop.name} @ {self.market_name}: {self.modal_price}/{self.unit}"


class CropListing(TimeStampedModel):
    """Farmer crop listing with atomic inventory tracking."""

    farmer = models.ForeignKey(
        FarmerProfile,
        on_delete=models.CASCADE,
        related_name="listings",
    )
    crop = models.ForeignKey(
        Crop,
        on_delete=models.PROTECT,
        related_name="listings",
    )
    variety = models.CharField(max_length=100, blank=True)
    quantity_total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    quantity_available = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    unit = models.CharField(
        max_length=20,
        choices=MeasurementUnit.choices,
        default=MeasurementUnit.KG,
    )
    expected_price_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    recommended_price_per_unit = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
    )
    harvest_date = models.DateField()
    available_from = models.DateField(db_index=True)
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    quality_grade = models.CharField(
        max_length=15,
        choices=QualityGrade.choices,
        default=QualityGrade.UNGRADED,
        db_index=True,
    )
    status = models.CharField(
        max_length=25,
        choices=ListingStatus.choices,
        default=ListingStatus.DRAFT,
        db_index=True,
    )
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity_total__gt=Decimal("0.00")),
                name="listing_quantity_total_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(quantity_available__gte=Decimal("0.00")),
                name="listing_quantity_available_non_negative",
            ),
            models.CheckConstraint(
                condition=models.Q(quantity_available__lte=models.F("quantity_total")),
                name="listing_available_lte_total",
            ),
            models.CheckConstraint(
                condition=models.Q(expected_price_per_unit__gt=Decimal("0.00")),
                name="listing_expected_price_positive",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.crop.name} ({self.quantity_available}/{self.quantity_total} {self.unit}) - {self.status}"


class ListingImage(TimeStampedModel):
    listing = models.ForeignKey(
        CropListing,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(upload_to="crop_listings/%Y/%m/")
    caption = models.CharField(max_length=150, blank=True)

    class Meta:
        ordering = ["id"]
