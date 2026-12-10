from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.models import AuditLog
from apps.users.models import UserRole
from apps.users.permissions import IsFarmer, IsFPOManager

from .models import FPO, FarmerProfile, FpoMembership, VerificationStatus
from .serializers import (
    FPOSerializer,
    FarmerProfileSerializer,
    FpoMembershipSerializer,
    FpoMembershipVerifySerializer,
)


class FPOViewSet(viewsets.ModelViewSet):
    """FPO directory and management. Creation restricted to FPO Managers and Admins."""

    queryset = FPO.objects.select_related("manager").all()
    serializer_class = FPOSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsFPOManager()]
        return [IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(manager=self.request.user)

    def perform_update(self, serializer):
        fpo = self.get_object()
        if self.request.user.role != UserRole.ADMIN and fpo.manager != self.request.user:
            raise PermissionDenied("You can only manage your own FPO.")
        serializer.save()


class FarmerProfileViewSet(viewsets.ModelViewSet):
    """
    Farmer profiles with strict object-level scoping:
    - Farmers see/edit only their own profile.
    - FPO managers see only farmers who have a membership in their managed FPOs.
    - Admins see all.
    """

    serializer_class = FarmerProfileSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsFarmer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = FarmerProfile.objects.select_related("user").order_by("-created_at")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.FARMER:
            return qs.filter(user=user)
        if user.role == UserRole.FPO_MANAGER:
            return qs.filter(fpo_memberships__fpo__manager=user).distinct()
        return qs.none()

    def perform_create(self, serializer):
        if hasattr(self.request.user, "farmer_profile"):
            raise ValidationError("Farmer profile already exists for this user.")
        serializer.save(user=self.request.user)

    def perform_update(self, serializer):
        profile = self.get_object()
        if self.request.user.role != UserRole.ADMIN and profile.user != self.request.user:
            raise PermissionDenied("You can only update your own farmer profile.")
        serializer.save()


class FpoMembershipViewSet(viewsets.ModelViewSet):
    """Farmer-to-FPO membership requests and FPO verification."""

    serializer_class = FpoMembershipSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsFarmer()]
        if self.action == "verify":
            return [IsFPOManager()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = FpoMembership.objects.select_related("farmer__user", "fpo").order_by("-created_at")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.FARMER:
            return qs.filter(farmer__user=user)
        if user.role == UserRole.FPO_MANAGER:
            return qs.filter(fpo__manager=user)
        return qs.none()

    def perform_create(self, serializer):
        profile = getattr(self.request.user, "farmer_profile", None)
        if profile is None:
            raise ValidationError("Create a FarmerProfile before joining an FPO.")
        serializer.save(farmer=profile)

    @action(detail=True, methods=["post"], url_path="verify")
    def verify(self, request, pk=None):
        membership = self.get_object()
        if request.user.role != UserRole.ADMIN and membership.fpo.manager != request.user:
            raise PermissionDenied("You can only verify memberships for your own FPO.")

        ser = FpoMembershipVerifySerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        new_status = ser.validated_data["status"]

        membership.status = new_status
        membership.verified_by = request.user
        membership.verified_at = timezone.now()
        membership.save(update_fields=["status", "verified_by", "verified_at", "updated_at"])

        if new_status == VerificationStatus.VERIFIED:
            membership.farmer.verification_status = VerificationStatus.VERIFIED
            membership.farmer.save(update_fields=["verification_status", "updated_at"])

        AuditLog.objects.create(
            actor=request.user,
            action="FPO_MEMBERSHIP_VERIFIED",
            target_model="FpoMembership",
            target_id=str(membership.pk),
            details={"status": new_status, "farmer_id": membership.farmer_id, "fpo_id": membership.fpo_id},
        )
        return Response(FpoMembershipSerializer(membership).data, status=status.HTTP_200_OK)
