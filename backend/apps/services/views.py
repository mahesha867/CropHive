from django.db import transaction
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.users.models import UserRole
from apps.users.permissions import IsAdminRole, IsFarmer

from .models import (
    CreditApplication,
    CreditStatus,
    StorageFacility,
    StorageReservation,
)
from .serializers import (
    CreditApplicationSerializer,
    StorageFacilitySerializer,
    StorageReservationSerializer,
)


class StorageFacilityViewSet(viewsets.ModelViewSet):
    queryset = StorageFacility.objects.all()
    serializer_class = StorageFacilitySerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAdminRole()]


class StorageReservationViewSet(viewsets.ModelViewSet):
    serializer_class = StorageReservationSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsFarmer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = StorageReservation.objects.select_related("facility", "farmer__user")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.FARMER:
            return qs.filter(farmer__user=user)
        return qs.none()

    @transaction.atomic
    def perform_create(self, serializer):
        profile = getattr(self.request.user, "farmer_profile", None)
        if profile is None:
            raise ValidationError("Create a FarmerProfile before reserving storage.")
        facility = StorageFacility.objects.select_for_update().get(
            pk=serializer.validated_data["facility"].pk
        )
        qty = serializer.validated_data["quantity_kg"]
        if facility.available_capacity_kg < qty:
            raise ValidationError("Insufficient cold storage capacity.")
        facility.available_capacity_kg -= qty
        facility.save(update_fields=["available_capacity_kg", "updated_at"])
        serializer.save(farmer=profile)


class CreditApplicationViewSet(viewsets.ModelViewSet):
    serializer_class = CreditApplicationSerializer

    def get_permissions(self):
        if self.action in ("create", "submit"):
            return [IsFarmer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = CreditApplication.objects.select_related("farmer__user")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.FARMER:
            return qs.filter(farmer__user=user)
        return qs.none()

    def perform_create(self, serializer):
        profile = getattr(self.request.user, "farmer_profile", None)
        if profile is None:
            raise ValidationError("Create a FarmerProfile before applying for credit.")
        serializer.save(farmer=profile, status=CreditStatus.DRAFT, is_simulated=True)

    @action(detail=True, methods=["post"], url_path="submit")
    def submit(self, request, pk=None):
        app = self.get_object()
        if app.status != CreditStatus.DRAFT:
            raise ValidationError("Only DRAFT credit applications can be submitted.")
        app.status = CreditStatus.SUBMITTED
        app.save(update_fields=["status", "updated_at"])
        return Response(CreditApplicationSerializer(app).data)
