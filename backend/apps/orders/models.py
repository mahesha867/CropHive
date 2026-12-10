import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models

from apps.buyers.models import BuyerProfile
from apps.core.models import TimeStampedModel
from apps.crops.models import CropListing
from apps.farmers.models import FarmerProfile


class OrderStatus(models.TextChoices):
    CREATED = "CREATED", "Created"
    CONFIRMED = "CONFIRMED", "Confirmed"
    QUALITY_CHECK = "QUALITY_CHECK", "Quality Check"
    AGGREGATION_PENDING = "AGGREGATION_PENDING", "Aggregation Pending"
    LOGISTICS_ASSIGNED = "LOGISTICS_ASSIGNED", "Logistics Assigned"
    PICKED_UP = "PICKED_UP", "Picked Up"
    IN_TRANSIT = "IN_TRANSIT", "In Transit"
    DELIVERED = "DELIVERED", "Delivered"
    PAYMENT_SETTLED = "PAYMENT_SETTLED", "Payment Settled"
    CANCELLED = "CANCELLED", "Cancelled"
    REJECTED = "REJECTED", "Rejected"
    DISPUTED = "DISPUTED", "Disputed"


ALLOWED_ORDER_TRANSITIONS: dict[str, set[str]] = {
    OrderStatus.CREATED: {OrderStatus.CONFIRMED, OrderStatus.CANCELLED, OrderStatus.REJECTED},
    OrderStatus.CONFIRMED: {
        OrderStatus.QUALITY_CHECK,
        OrderStatus.AGGREGATION_PENDING,
        OrderStatus.LOGISTICS_ASSIGNED,
        OrderStatus.CANCELLED,
    },
    OrderStatus.QUALITY_CHECK: {
        OrderStatus.AGGREGATION_PENDING,
        OrderStatus.LOGISTICS_ASSIGNED,
        OrderStatus.REJECTED,
    },
    OrderStatus.AGGREGATION_PENDING: {OrderStatus.LOGISTICS_ASSIGNED, OrderStatus.CANCELLED},
    OrderStatus.LOGISTICS_ASSIGNED: {OrderStatus.PICKED_UP, OrderStatus.CANCELLED},
    OrderStatus.PICKED_UP: {OrderStatus.IN_TRANSIT, OrderStatus.DELIVERED},
    OrderStatus.IN_TRANSIT: {OrderStatus.DELIVERED, OrderStatus.DISPUTED},
    OrderStatus.DELIVERED: {OrderStatus.PAYMENT_SETTLED, OrderStatus.DISPUTED},
    OrderStatus.DISPUTED: {OrderStatus.PAYMENT_SETTLED, OrderStatus.CANCELLED},
    OrderStatus.PAYMENT_SETTLED: set(),
    OrderStatus.CANCELLED: set(),
    OrderStatus.REJECTED: set(),
}


def generate_order_number() -> str:
    return f"CH-{uuid.uuid4().hex[:10].upper()}"


class Order(TimeStampedModel):
    order_number = models.CharField(
        max_length=32, unique=True, default=generate_order_number
    )
    buyer = models.ForeignKey(
        BuyerProfile,
        on_delete=models.PROTECT,
        related_name="orders",
    )
    status = models.CharField(
        max_length=25,
        choices=OrderStatus.choices,
        default=OrderStatus.CREATED,
        db_index=True,
    )
    total_amount = models.DecimalField(
        max_digits=14,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    delivery_address = models.TextField()
    delivery_district = models.CharField(max_length=100)
    delivery_state = models.CharField(max_length=100)
    idempotency_key = models.CharField(
        max_length=64, unique=True, null=True, blank=True
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.order_number} ({self.status})"


class OrderItem(TimeStampedModel):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    listing = models.ForeignKey(
        CropListing, on_delete=models.PROTECT, related_name="order_items"
    )
    farmer = models.ForeignKey(
        FarmerProfile, on_delete=models.PROTECT, related_name="order_items"
    )
    quantity = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    line_total = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=Decimal("0.00")),
                name="order_item_quantity_positive",
            )
        ]


class InventoryReservation(TimeStampedModel):
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="reservations"
    )
    listing = models.ForeignKey(
        CropListing, on_delete=models.CASCADE, related_name="reservations"
    )
    quantity_reserved = models.DecimalField(max_digits=12, decimal_places=2)
    is_active = models.BooleanField(default=True, db_index=True)


class OrderEvent(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="events")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )
    from_status = models.CharField(max_length=25, blank=True)
    to_status = models.CharField(max_length=25)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
