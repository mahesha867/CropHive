from django.db.models import Q
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.core.models import AuditLog
from apps.users.models import UserRole
from apps.users.permissions import IsAdminRole, IsFarmer

from .filters import CropListingFilter
from .models import (
    Crop,
    CropCategory,
    CropListing,
    ListingStatus,
    PriceReference,
)
from .serializers import (
    CropCategorySerializer,
    CropListingSerializer,
    CropSerializer,
    ListingImageSerializer,
    PriceReferenceSerializer,
)


class CropCategoryViewSet(viewsets.ModelViewSet):
    queryset = CropCategory.objects.all()
    serializer_class = CropCategorySerializer

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAdminRole()]


class CropViewSet(viewsets.ModelViewSet):
    queryset = Crop.objects.select_related("category").all()
    serializer_class = CropSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["name", "category__name"]
    ordering_fields = ["name"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAdminRole()]


class PriceReferenceViewSet(viewsets.ModelViewSet):
    queryset = PriceReference.objects.select_related("crop").all()
    serializer_class = PriceReferenceSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["crop__name", "market_name", "district", "state"]
    ordering_fields = ["recorded_at", "modal_price"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        return [IsAdminRole()]


class CropListingViewSet(viewsets.ModelViewSet):
    """
    Marketplace listings & farmer listing management.
    - Buyers/Anonymous see only ACTIVE and PARTIALLY_SOLD listings.
    - Farmers see their own listings (any status) + active marketplace listings.
    - FPO managers see listings of farmers in their FPOs + active listings.
    - Admins see all.
    """

    serializer_class = CropListingSerializer
    filterset_class = CropListingFilter
    search_fields = ["crop__name", "variety", "district", "state", "description"]
    ordering_fields = [
        "expected_price_per_unit",
        "created_at",
        "available_from",
        "quantity_available",
    ]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [AllowAny()]
        if self.action in ("create", "upload_image", "submit_for_verification"):
            return [IsFarmer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = CropListing.objects.select_related(
            "farmer__user", "crop__category"
        ).prefetch_related("images")

        public_statuses = (ListingStatus.ACTIVE, ListingStatus.PARTIALLY_SOLD)

        if not user or not user.is_authenticated:
            return qs.filter(status__in=public_statuses)

        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs

        if user.role == UserRole.FARMER:
            return qs.filter(Q(status__in=public_statuses) | Q(farmer__user=user))

        if user.role == UserRole.FPO_MANAGER:
            return qs.filter(
                Q(status__in=public_statuses)
                | Q(farmer__fpo_memberships__fpo__manager=user)
            ).distinct()

        return qs.filter(status__in=public_statuses)

    def perform_create(self, serializer):
        profile = getattr(self.request.user, "farmer_profile", None)
        if profile is None:
            raise ValidationError("Create a FarmerProfile before creating crop listings.")
        serializer.save(farmer=profile)

    def perform_update(self, serializer):
        listing = self.get_object()
        if self.request.user.role != UserRole.ADMIN and listing.farmer.user != self.request.user:
            raise PermissionDenied("You can only edit your own crop listings.")
        serializer.save()

    @action(detail=True, methods=["post"], url_path="submit")
    def submit_for_verification(self, request, pk=None):
        listing = self.get_object()
        if request.user.role != UserRole.ADMIN and listing.farmer.user != request.user:
            raise PermissionDenied("You can only submit your own listing.")
        if listing.status != ListingStatus.DRAFT:
            raise ValidationError("Only DRAFT listings can be submitted for verification.")
        listing.status = ListingStatus.PENDING_VERIFICATION
        listing.save(update_fields=["status", "updated_at"])
        AuditLog.objects.create(
            actor=request.user,
            action="LISTING_SUBMITTED",
            target_model="CropListing",
            target_id=str(listing.pk),
        )
        return Response(CropListingSerializer(listing, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        listing = self.get_object()
        if request.user.role != UserRole.ADMIN and listing.farmer.user != request.user:
            raise PermissionDenied("You can only cancel your own listing.")
        if listing.status in (ListingStatus.SOLD, ListingStatus.CANCELLED):
            raise ValidationError("Listing cannot be cancelled in its current state.")
        listing.status = ListingStatus.CANCELLED
        listing.save(update_fields=["status", "updated_at"])
        return Response(CropListingSerializer(listing, context={"request": request}).data)

    @action(
        detail=True,
        methods=["post"],
        url_path="images",
        parser_classes=[MultiPartParser, FormParser],
    )
    def upload_image(self, request, pk=None):
        listing = self.get_object()
        if request.user.role != UserRole.ADMIN and listing.farmer.user != request.user:
            raise PermissionDenied("You can only upload images to your own listing.")
        serializer = ListingImageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(listing=listing)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
