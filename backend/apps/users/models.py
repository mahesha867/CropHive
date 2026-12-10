from django.contrib.auth.models import AbstractUser
from django.db import models


class UserRole(models.TextChoices):
    FARMER = "FARMER", "Farmer"
    FPO_MANAGER = "FPO_MANAGER", "FPO Manager"
    BUYER = "BUYER", "Buyer"
    TRANSPORTER = "TRANSPORTER", "Transporter"
    ADMIN = "ADMIN", "Administrator"


class LanguageChoices(models.TextChoices):
    ENGLISH = "en", "English"
    TAMIL = "ta", "Tamil"
    HINDI = "hi", "Hindi"


class User(AbstractUser):
    """Custom CropHive user with role-based access and language preference."""

    phone = models.CharField(max_length=20, unique=True, null=True, blank=True)
    role = models.CharField(
        max_length=20,
        choices=UserRole.choices,
        default=UserRole.BUYER,
        db_index=True,
    )
    preferred_language = models.CharField(
        max_length=5,
        choices=LanguageChoices.choices,
        default=LanguageChoices.ENGLISH,
    )
    is_verified = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"{self.username} ({self.role})"
