from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.core.models import TimeStampedModel
from apps.orders.models import Order


class ShipmentStatus(models.TextChoices):
    ASSIGNED = "ASSIGNED", "Assigned"
    ACCEPTED = "ACCEPTED", "Accepted by Transporter"
    PICKED_UP = "PICKED_UP", "Picked Up"
    IN_TRANSIT = "IN_TRANSIT", "In Transit"
    DELIVERED = "DELIVERED", "Delivered"
    CANCELLED = "CANCELLED", "Cancelled"


class RouteMethod(models.TextChoices):
    CALCULATED = "CALCULATED", "Calculated (GPS Nearest-Neighbor)"
    ESTIMATED = "ESTIMATED", "Estimated (District Fallback)"
    MANUALLY_ASSIGNED = "MANUALLY_ASSIGNED", "Manually Assigned"
    SIMULATED = "SIMULATED", "Simulated"


class StopType(models.TextChoices):
    PICKUP = "PICKUP", "Farm Pickup"
    DELIVERY = "DELIVERY", "Buyer Delivery"


class TransporterProfile(TimeStampedModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="transporter_profile",
    )
    company_name = models.CharField(max_length=150, blank=True)
    license_number = models.CharField(max_length=60)
    base_district = models.CharField(max_length=100, db_index=True)
    base_state = models.CharField(max_length=100, db_index=True)
    is_available = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.company_name or self.user.username} ({self.base_district})"


class Vehicle(TimeStampedModel):
    transporter = models.ForeignKey(
        TransporterProfile, on_delete=models.CASCADE, related_name="vehicles"
    )
    registration_number = models.CharField(max_length=32, unique=True)
    vehicle_type = models.CharField(max_length=60)
    capacity_kg = models.DecimalField(
        max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal("1.00"))]
    )
    is_refrigerated = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacity_kg__gt=Decimal("0.00")),
                name="vehicle_capacity_positive",
            )
        ]

    def __str__(self) -> str:
        return f"{self.registration_number} ({self.capacity_kg} kg)"


class Shipment(TimeStampedModel):
    transporter = models.ForeignKey(
        TransporterProfile,
        on_delete=models.PROTECT,
        related_name="shipments",
        null=True,
        blank=True,
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="shipments",
        null=True,
        blank=True,
    )
    orders = models.ManyToManyField(Order, related_name="shipments", blank=True)
    total_load_kg = models.DecimalField(
        max_digits=12, decimal_places=2, default=Decimal("0.00")
    )
    status = models.CharField(
        max_length=20,
        choices=ShipmentStatus.choices,
        default=ShipmentStatus.ASSIGNED,
        db_index=True,
    )
    route_method = models.CharField(
        max_length=25,
        choices=RouteMethod.choices,
        default=RouteMethod.ESTIMATED,
    )
    estimated_distance_km = models.DecimalField(
        max_digits=8, decimal_places=2, null=True, blank=True
    )
    estimated_duration_hours = models.DecimalField(
        max_digits=6, decimal_places=2, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]


class ShipmentStop(TimeStampedModel):
    shipment = models.ForeignKey(
        Shipment, on_delete=models.CASCADE, related_name="stops"
    )
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="shipment_stops"
    )
    stop_type = models.CharField(max_length=15, choices=StopType.choices)
    sequence = models.PositiveIntegerField()
    location_label = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["sequence"]


class DeliveryConfirmation(TimeStampedModel):
    shipment = models.OneToOneField(
        Shipment, on_delete=models.CASCADE, related_name="delivery_confirmation"
    )
    confirmed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT
    )
    receiver_name = models.CharField(max_length=120)
    delivered_at = models.DateTimeField()
    notes = models.TextField(blank=True)
