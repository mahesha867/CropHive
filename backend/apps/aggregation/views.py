from decimal import Decimal

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.models import AuditLog
from apps.crops.models import CropListing, ListingStatus
from apps.orders.models import (
    InventoryReservation,
    Order,
    OrderEvent,
    OrderItem,
    OrderStatus,
)
from apps.orders.serializers import OrderSerializer
from apps.users.models import UserRole

from .models import Aggregation, AggregationContribution, AggregationStatus
from .serializers import AggregationSerializer, ContributeListingSerializer


class AggregationViewSet(viewsets.ModelViewSet):
    """Bulk order aggregation combining compatible farmer produce."""

    serializer_class = AggregationSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Aggregation.objects.select_related("crop", "fpo", "buyer__user")
            .prefetch_related("contributions__farmer__user", "contributions__listing")
            .all()
        )

    def perform_create(self, serializer):
        user = self.request.user
        if user.role not in (UserRole.BUYER, UserRole.FPO_MANAGER, UserRole.ADMIN):
            raise PermissionDenied("Only buyers, FPO managers, or admins may create aggregations.")
        buyer_profile = getattr(user, "buyer_profile", None) if user.role == UserRole.BUYER else None
        serializer.save(buyer=buyer_profile or serializer.validated_data.get("buyer"))

    @action(detail=True, methods=["post"], url_path="contribute")
    @transaction.atomic
    def contribute(self, request, pk=None):
        agg = Aggregation.objects.select_for_update().get(pk=self.get_object().pk)
        if agg.status not in (AggregationStatus.OPEN, AggregationStatus.READY_FOR_REVIEW):
            raise ValidationError("Aggregation is no longer open for contributions.")

        ser = ContributeListingSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        listing = CropListing.objects.select_for_update().filter(
            pk=ser.validated_data["listing_id"]
        ).first()
        if listing is None:
            raise ValidationError("Listing not found.")

        if (
            request.user.role == UserRole.FARMER
            and listing.farmer.user != request.user
        ):
            raise PermissionDenied("Farmers may only contribute their own listings.")

        # Strict compatibility checks
        if listing.crop_id != agg.crop_id:
            raise ValidationError("Incompatible crop for this aggregation.")
        if listing.quality_grade != agg.quality_grade:
            raise ValidationError(
                f"Incompatible quality grade: expected {agg.quality_grade}, got {listing.quality_grade}."
            )
        if listing.unit != agg.unit:
            raise ValidationError(f"Incompatible unit: expected {agg.unit}, got {listing.unit}.")
        if listing.status not in (ListingStatus.ACTIVE, ListingStatus.PARTIALLY_SOLD):
            raise ValidationError("Only ACTIVE or PARTIALLY_SOLD listings can be aggregated.")
        if listing.available_from > agg.delivery_window_end:
            raise ValidationError("Listing availability date exceeds delivery window.")

        qty = ser.validated_data["quantity_contributed"]
        if listing.quantity_available < qty:
            raise ValidationError("Insufficient available quantity on listing.")

        AggregationContribution.objects.create(
            aggregation=agg,
            listing=listing,
            farmer=listing.farmer,
            quantity_contributed=qty,
        )
        agg.combined_quantity += qty
        if agg.combined_quantity >= agg.target_quantity:
            agg.status = AggregationStatus.READY_FOR_REVIEW
        agg.save(update_fields=["combined_quantity", "status", "updated_at"])

        return Response(AggregationSerializer(agg).data, status=status.HTTP_200_OK)

    @action(detail=True, methods=["post"], url_path="approve")
    def approve(self, request, pk=None):
        agg = self.get_object()
        user = request.user
        if not (user.is_superuser or user.role == UserRole.ADMIN):
            if user.role != UserRole.FPO_MANAGER or (agg.fpo and agg.fpo.manager != user):
                raise PermissionDenied("Only the managing FPO manager or admin may approve.")
        if agg.combined_quantity <= Decimal("0.00"):
            raise ValidationError("Cannot approve an empty aggregation.")
        agg.status = AggregationStatus.APPROVED
        agg.save(update_fields=["status", "updated_at"])
        AuditLog.objects.create(
            actor=user,
            action="AGGREGATION_APPROVED",
            target_model="Aggregation",
            target_id=str(agg.pk),
            details={"combined_quantity": str(agg.combined_quantity)},
        )
        return Response(AggregationSerializer(agg).data)

    @action(detail=True, methods=["post"], url_path="fulfill")
    @transaction.atomic
    def fulfill(self, request, pk=None):
        agg = Aggregation.objects.select_for_update().get(pk=self.get_object().pk)
        if agg.status != AggregationStatus.APPROVED:
            raise ValidationError("Aggregation must be APPROVED before fulfillment.")
        if agg.buyer is None:
            raise ValidationError("Aggregation must have an assigned buyer to fulfill.")

        order = Order.objects.create(
            buyer=agg.buyer,
            status=OrderStatus.CONFIRMED,
            delivery_address=agg.buyer.delivery_address,
            delivery_district=agg.destination_district,
            delivery_state=agg.destination_state,
        )
        total = Decimal("0.00")
        for contrib in agg.contributions.select_related("listing", "farmer").all():
            listing = CropListing.objects.select_for_update().get(pk=contrib.listing_id)
            qty = contrib.quantity_contributed
            if listing.quantity_available < qty:
                raise ValidationError(
                    f"Listing {listing.pk} no longer has {qty} available."
                )
            unit_price = listing.expected_price_per_unit
            line_total = (qty * unit_price).quantize(Decimal("0.01"))
            total += line_total

            listing.quantity_available -= qty
            listing.status = (
                ListingStatus.SOLD
                if listing.quantity_available == Decimal("0.00")
                else ListingStatus.PARTIALLY_SOLD
            )
            listing.save(update_fields=["quantity_available", "status", "updated_at"])

            OrderItem.objects.create(
                order=order,
                listing=listing,
                farmer=contrib.farmer,
                quantity=qty,
                unit_price=unit_price,
                line_total=line_total,
            )
            InventoryReservation.objects.create(
                order=order,
                listing=listing,
                quantity_reserved=qty,
                is_active=True,
            )

        order.total_amount = total
        order.save(update_fields=["total_amount", "updated_at"])
        OrderEvent.objects.create(
            order=order,
            actor=request.user,
            from_status="",
            to_status=OrderStatus.CONFIRMED,
            notes=f"Created from Aggregation #{agg.pk}.",
        )

        agg.status = AggregationStatus.FULFILLED
        agg.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
