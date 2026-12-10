from rest_framework import viewsets
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated

from apps.users.models import UserRole
from apps.users.permissions import IsBuyer

from .models import BuyerProfile
from .serializers import BuyerProfileSerializer


class BuyerProfileViewSet(viewsets.ModelViewSet):
    """Buyer profile management scoped to owner or Admin."""

    serializer_class = BuyerProfileSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsBuyer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = BuyerProfile.objects.select_related("user").order_by("-created_at")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.BUYER:
            return qs.filter(user=user)
        return qs.none()

    def perform_create(self, serializer):
        if hasattr(self.request.user, "buyer_profile"):
            raise ValidationError("Buyer profile already exists for this user.")
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        profile = self.get_object()
        if self.request.user.role != UserRole.ADMIN and profile.user != self.request.user:
            raise PermissionDenied("You can only update your own buyer profile.")
        serializer.save()
