from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.models import AuditLog
from apps.orders.models import OrderEvent, OrderStatus
from apps.users.models import UserRole
from apps.users.permissions import IsAdminRole

from .models import Dispute, DisputeStatus, Notification, Rating
from .serializers import (
    DisputeResolveSerializer,
    DisputeSerializer,
    NotificationSerializer,
    RatingSerializer,
)


class RatingViewSet(viewsets.ModelViewSet):
    """Transaction-gated ratings: only completed orders may be rated."""

    serializer_class = RatingSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        return Rating.objects.select_related("order", "rater", "ratee").all()

    def perform_create(self, serializer):
        order = serializer.validated_data["order"]
        if order.status not in (OrderStatus.DELIVERED, OrderStatus.PAYMENT_SETTLED):
            raise ValidationError(
                "Ratings are only permitted for DELIVERED or PAYMENT_SETTLED orders."
            )
        user = self.request.user
        if user.role != UserRole.ADMIN:
            is_buyer = order.buyer.user == user
            is_farmer = order.items.filter(farmer__user=user).exists()
            if not (is_buyer or is_farmer):
                raise PermissionDenied("You can only rate orders you participated in.")
        serializer.save(rater=user)


class DisputeViewSet(viewsets.ModelViewSet):
    """Dispute creation and admin-only resolution with audit logs."""

    serializer_class = DisputeSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Dispute.objects.select_related("order", "raised_by", "resolved_by")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        return qs.filter(raised_by=user)

    @transaction.atomic
    def perform_create(self, serializer):
        order = serializer.validated_data["order"]
        user = self.request.user
        dispute = serializer.save(raised_by=user, status=DisputeStatus.OPEN)

        prev = order.status
        if prev != OrderStatus.DISPUTED:
            order.status = OrderStatus.DISPUTED
            order.save(update_fields=["status", "updated_at"])
            OrderEvent.objects.create(
                order=order,
                actor=user,
                from_status=prev,
                to_status=OrderStatus.DISPUTED,
                notes=f"Dispute #{dispute.pk} opened.",
            )

    @action(detail=True, methods=["post"], url_path="resolve", permission_classes=[IsAdminRole])
    @transaction.atomic
    def resolve(self, request, pk=None):
        dispute = self.get_object()
        ser = DisputeResolveSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        dispute.status = ser.validated_data["status"]
        dispute.resolution_notes = ser.validated_data["resolution_notes"]
        dispute.resolved_by = request.user
        dispute.resolved_at = timezone.now()
        dispute.save(
            update_fields=[
                "status",
                "resolution_notes",
                "resolved_by",
                "resolved_at",
                "updated_at",
            ]
        )

        AuditLog.objects.create(
            actor=request.user,
            action="DISPUTE_RESOLVED",
            target_model="Dispute",
            target_id=str(dispute.pk),
            details={
                "order_id": dispute.order_id,
                "status": dispute.status,
                "resolution_notes": dispute.resolution_notes,
            },
        )
        Notification.objects.create(
            user=dispute.raised_by,
            title=f"Dispute #{dispute.pk} {dispute.status}",
            message=dispute.resolution_notes,
        )
        return Response(DisputeSerializer(dispute).data, status=status.HTTP_200_OK)


class NotificationViewSet(viewsets.ModelViewSet):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch", "head", "options"]

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)
