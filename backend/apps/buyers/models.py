from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class BuyerType(models.TextChoices):
    CONSUMER = "CONSUMER", "Individual Consumer"
    RETAILER = "RETAILER", "Retailer"
    HORECA = "HORECA", "Restaurant / HORECA"
    INSTITUTIONAL = "INSTITUTIONAL", "Institutional Purchaser"


class BuyerProfile(TimeStampedModel):
    """Buyer profile for consumers, retailers, HORECA, and institutional purchasers."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="buyer_profile",
    )
    buyer_type = models.CharField(
        max_length=20,
        choices=BuyerType.choices,
        default=BuyerType.CONSUMER,
        db_index=True,
    )
    organization_name = models.CharField(max_length=150, blank=True)
    gstin = models.CharField(max_length=20, blank=True)
    district = models.CharField(max_length=100, db_index=True)
    state = models.CharField(max_length=100, db_index=True)
    delivery_address = models.TextField()

    def __str__(self) -> str:
        label = self.organization_name or self.user.username
        return f"{label} ({self.buyer_type})"
