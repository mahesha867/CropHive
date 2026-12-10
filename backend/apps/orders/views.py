from decimal import Decimal

from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.crops.models import CropListing, ListingStatus
from apps.users.models import UserRole
from apps.users.permissions import IsBuyer

from .models import (
    ALLOWED_ORDER_TRANSITIONS,
    InventoryReservation,
    Order,
    OrderEvent,
    OrderItem,
    OrderStatus,
)
from .serializers import (
    CreateOrderSerializer,
    OrderSerializer,
    OrderTransitionSerializer,
)


def _release_reservations(order: Order) -> None:
    """Restore reserved inventory back to CropListing when an order is cancelled/rejected."""
    reservations = (
        InventoryReservation.objects.select_for_update()
        .select_related("listing")
        .filter(order=order, is_active=True)
    )
    for res in reservations:
        listing = CropListing.objects.select_for_update().get(pk=res.listing_id)
        listing.quantity_available += res.quantity_reserved
        if listing.status == ListingStatus.SOLD and listing.quantity_available > 0:
            listing.status = (
                ListingStatus.ACTIVE
                if listing.quantity_available == listing.quantity_total
                else ListingStatus.PARTIALLY_SOLD
            )
        elif listing.status == ListingStatus.PARTIALLY_SOLD and listing.quantity_available == listing.quantity_total:
            listing.status = ListingStatus.ACTIVE
        listing.save(update_fields=["quantity_available", "status", "updated_at"])
        res.is_active = False
        res.save(update_fields=["is_active", "updated_at"])


class OrderViewSet(viewsets.ModelViewSet):
    """Order placement with atomic inventory reservation and lifecycle transitions."""

    serializer_class = OrderSerializer
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.action == "create":
            return [IsBuyer()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = (
            Order.objects.select_related("buyer__user")
            .prefetch_related("items__listing__crop", "items__farmer__user", "events__actor")
            .distinct()
        )
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.BUYER:
            return qs.filter(buyer__user=user)
        if user.role == UserRole.FARMER:
            return qs.filter(items__farmer__user=user)
        if user.role == UserRole.FPO_MANAGER:
            return qs.filter(items__farmer__fpo_memberships__fpo__manager=user)
        if user.role == UserRole.TRANSPORTER:
            return qs.filter(
                status__in=[
                    OrderStatus.LOGISTICS_ASSIGNED,
                    OrderStatus.PICKED_UP,
                    OrderStatus.IN_TRANSIT,
                    OrderStatus.DELIVERED,
                ]
            )
        return qs.none()

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        buyer_profile = getattr(request.user, "buyer_profile", None)
        if buyer_profile is None:
            raise ValidationError("Create a BuyerProfile before placing an order.")

        ser = CreateOrderSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data

        idem_key = data.get("idempotency_key") or None
        if idem_key:
            existing = Order.objects.filter(idempotency_key=idem_key).first()
            if existing:
                return Response(OrderSerializer(existing).data, status=status.HTTP_200_OK)

        order = Order.objects.create(
            buyer=buyer_profile,
            status=OrderStatus.CREATED,
            delivery_address=data.get("delivery_address") or buyer_profile.delivery_address,
            delivery_district=data.get("delivery_district") or buyer_profile.district,
            delivery_state=data.get("delivery_state") or buyer_profile.state,
            idempotency_key=idem_key,
        )

        total = Decimal("0.00")
        for item_data in data["items"]:
            listing = CropListing.objects.select_for_update().filter(
                pk=item_data["listing_id"]
            ).first()
            if listing is None:
                raise ValidationError(f"Listing {item_data['listing_id']} not found.")
            if listing.status not in (ListingStatus.ACTIVE, ListingStatus.PARTIALLY_SOLD):
                raise ValidationError(
                    f"Listing {listing.pk} is not available for purchase (status={listing.status})."
                )
            qty = item_data["quantity"]
            if listing.quantity_available < qty:
                raise ValidationError(
                    f"Insufficient quantity for listing {listing.pk}: requested {qty}, available {listing.quantity_available}."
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
                farmer=listing.farmer,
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
            to_status=OrderStatus.CREATED,
            notes="Order placed and inventory reserved.",
        )
        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="transition")
    @transaction.atomic
    def transition(self, request, pk=None):
        order = Order.objects.select_for_update().get(pk=self.get_object().pk)
        ser = OrderTransitionSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        to_status = ser.validated_data["to_status"]
        notes = ser.validated_data.get("notes", "")

        allowed = ALLOWED_ORDER_TRANSITIONS.get(order.status, set())
        if to_status not in allowed:
            raise ValidationError(
                f"Invalid order transition from {order.status} to {to_status}."
            )

        user = request.user
        role = user.role
        if not (user.is_superuser or role == UserRole.ADMIN):
            if to_status == OrderStatus.CANCELLED and role != UserRole.BUYER:
                raise PermissionDenied("Only the buyer or admin may cancel this order.")
            if to_status in (OrderStatus.CONFIRMED, OrderStatus.REJECTED) and role not in (
                UserRole.FARMER,
                UserRole.FPO_MANAGER,
            ):
                raise PermissionDenied("Only farmer or FPO manager may confirm/reject.")
            if to_status in (OrderStatus.PICKED_UP, OrderStatus.IN_TRANSIT, OrderStatus.DELIVERED) and role not in (
                UserRole.TRANSPORTER,
                UserRole.FPO_MANAGER,
            ):
                raise PermissionDenied("Only transporter, FPO manager, or admin may update transit status.")

        prev = order.status
        order.status = to_status
        order.save(update_fields=["status", "updated_at"])

        if to_status in (OrderStatus.CANCELLED, OrderStatus.REJECTED):
            _release_reservations(order)

        OrderEvent.objects.create(
            order=order,
            actor=user,
            from_status=prev,
            to_status=to_status,
            notes=notes,
        )
        return Response(OrderSerializer(order).data, status=status.HTTP_200_OK)
