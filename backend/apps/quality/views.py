from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.core.models import AuditLog
from apps.crops.models import ListingStatus
from apps.users.models import UserRole
from apps.users.permissions import IsAdminRole, IsFPOManager

from .models import (
    QualityChecklist,
    QualityVerification,
    VerificationOutcome,
)
from .serializers import (
    QualityChecklistSerializer,
    QualityEvidenceSerializer,
    QualityVerificationSerializer,
)


class QualityChecklistViewSet(viewsets.ModelViewSet):
    queryset = QualityChecklist.objects.select_related("category").all()
    serializer_class = QualityChecklistSerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAdminRole()]


class QualityVerificationViewSet(viewsets.ModelViewSet):
    """
    FPO Managers verify listings belonging to farmers in their managed FPOs.
    Admins can verify any listing.
    """

    serializer_class = QualityVerificationSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "upload_evidence"):
            return [IsFPOManager()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = QualityVerification.objects.select_related(
            "listing__crop", "listing__farmer__user", "verifier"
        ).prefetch_related("evidence_items")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.FPO_MANAGER:
            return qs.filter(listing__farmer__fpo_memberships__fpo__manager=user).distinct()
        if user.role == UserRole.FARMER:
            return qs.filter(listing__farmer__user=user)
        return qs.filter(outcome=VerificationOutcome.VERIFIED)

    def _assert_fpo_scope(self, user, listing):
        if user.is_superuser or user.role == UserRole.ADMIN:
            return
        in_managed_fpo = listing.farmer.fpo_memberships.filter(
            fpo__manager=user
        ).exists()
        if not in_managed_fpo:
            raise PermissionDenied(
                "You can only verify listings of farmers associated with your FPO."
            )

    @transaction.atomic
    def perform_create(self, serializer):
        listing = serializer.validated_data["listing"]
        self._assert_fpo_scope(self.request.user, listing)

        outcome = serializer.validated_data.get("outcome", VerificationOutcome.PENDING)
        verified_at = timezone.now() if outcome != VerificationOutcome.PENDING else None
        verification = serializer.save(verifier=self.request.user, verified_at=verified_at)

        if outcome == VerificationOutcome.VERIFIED:
            listing.quality_grade = verification.quality_grade
            listing.status = ListingStatus.ACTIVE
            listing.save(update_fields=["quality_grade", "status", "updated_at"])
        elif outcome == VerificationOutcome.REJECTED:
            listing.status = ListingStatus.DRAFT
            listing.save(update_fields=["status", "updated_at"])

        AuditLog.objects.create(
            actor=self.request.user,
            action="QUALITY_VERIFICATION_RECORDED",
            target_model="QualityVerification",
            target_id=str(verification.pk),
            details={
                "listing_id": listing.pk,
                "outcome": outcome,
                "quality_grade": verification.quality_grade,
            },
        )

    @action(
        detail=True,
        methods=["post"],
        url_path="evidence",
        parser_classes=[MultiPartParser, FormParser],
    )
    def upload_evidence(self, request, pk=None):
        verification = self.get_object()
        self._assert_fpo_scope(request.user, verification.listing)
        ser = QualityEvidenceSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save(verification=verification)
        return Response(ser.data, status=status.HTTP_201_CREATED)
