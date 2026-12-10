import uuid

from django.db import models

from apps.core.models import TimeStampedModel
from apps.orders.models import Order


class PaymentStatus(models.TextChoices):
    INITIATED = "INITIATED", "Initiated"
    CAPTURED = "CAPTURED", "Captured (Sandbox)"
    SETTLED = "SETTLED", "Settled to Seller"
    REFUNDED = "REFUNDED", "Refunded"
    FAILED = "FAILED", "Failed"


def generate_txn_ref() -> str:
    return f"SIM-TXN-{uuid.uuid4().hex[:12].upper()}"


class Payment(TimeStampedModel):
    """Sandbox/Simulated payment record. Never stores raw card or UPI PIN data."""

    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="payments")
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    transaction_reference = models.CharField(
        max_length=64, unique=True, default=generate_txn_ref
    )
    idempotency_key = models.CharField(
        max_length=64, unique=True, null=True, blank=True
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.INITIATED,
        db_index=True,
    )
    provider_mode = models.CharField(max_length=20, default="SIMULATED")
    is_simulated = models.BooleanField(default=True)

    class Meta:
        ordering = ["-created_at"]


class PaymentEvent(models.Model):
    payment = models.ForeignKey(
        Payment, on_delete=models.CASCADE, related_name="events"
    )
    event_type = models.CharField(max_length=40)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]
