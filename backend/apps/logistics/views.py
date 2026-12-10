from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.orders.models import Order, OrderEvent, OrderStatus
from apps.users.models import UserRole
from apps.users.permissions import IsTransporter

from .models import (
    DeliveryConfirmation,
    Shipment,
    ShipmentStatus,
    ShipmentStop,
    StopType,
    TransporterProfile,
    Vehicle,
)
from .routing import (
    RouteStopInput,
    compute_order_weight_kg,
    plan_nearest_neighbor_route,
)
from .serializers import (
    ConfirmDeliveryInputSerializer,
    CreateShipmentSerializer,
    ShipmentSerializer,
    ShipmentStatusUpdateSerializer,
    TransporterProfileSerializer,
    VehicleSerializer,
)


class TransporterProfileViewSet(viewsets.ModelViewSet):
    serializer_class = TransporterProfileSerializer

    def get_permissions(self):
        if self.action == "create":
            return [IsTransporter()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = TransporterProfile.objects.select_related("user").order_by("-created_at")
        if user.is_superuser or user.role in (UserRole.ADMIN, UserRole.FPO_MANAGER):
            return qs
        if user.role == UserRole.TRANSPORTER:
            return qs.filter(user=user)
        return qs.filter(is_available=True)

    def perform_create(self, serializer):
        if hasattr(self.request.user, "transporter_profile"):
            raise ValidationError("Transporter profile already exists.")
        serializer.save(user=self.request.user)


class VehicleViewSet(viewsets.ModelViewSet):
    serializer_class = VehicleSerializer

    def get_permissions(self):
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsTransporter()]
        return [IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        qs = Vehicle.objects.select_related("transporter__user").order_by("-created_at")
        if user.role == UserRole.TRANSPORTER:
            return qs.filter(transporter__user=user)
        return qs.filter(is_active=True)

    def perform_create(self, serializer):
        profile = getattr(self.request.user, "transporter_profile", None)
        if profile is None:
            raise ValidationError("Create a TransporterProfile before adding vehicles.")
        serializer.save(transporter=profile)


class ShipmentViewSet(viewsets.ModelViewSet):
    """Shared truckload planning, capacitated routing, and delivery confirmation."""

    serializer_class = ShipmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = (
            Shipment.objects.select_related("transporter__user", "vehicle")
            .prefetch_related("stops", "orders", "delivery_confirmation")
            .distinct()
        )
        if user.is_superuser or user.role in (UserRole.ADMIN, UserRole.FPO_MANAGER):
            return qs
        if user.role == UserRole.TRANSPORTER:
            return qs.filter(transporter__user=user)
        if user.role == UserRole.BUYER:
            return qs.filter(orders__buyer__user=user)
        if user.role == UserRole.FARMER:
            return qs.filter(orders__items__farmer__user=user)
        return qs.none()

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        if request.user.role not in (UserRole.FPO_MANAGER, UserRole.ADMIN, UserRole.TRANSPORTER):
            raise PermissionDenied("Only FPO managers, transporters, or admins may create shipments.")

        ser = CreateShipmentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        data = ser.validated_data

        orders = list(
            Order.objects.select_for_update()
            .prefetch_related("items__listing", "items__farmer")
            .filter(pk__in=data["order_ids"])
        )
        if len(orders) != len(set(data["order_ids"])):
            raise ValidationError("One or more order IDs were not found.")

        total_load = Decimal("0.00")
        pickups: list[RouteStopInput] = []
        deliveries: list[RouteStopInput] = []

        for ord_obj in orders:
            if ord_obj.status not in (
                OrderStatus.CREATED,
                OrderStatus.CONFIRMED,
                OrderStatus.AGGREGATION_PENDING,
            ):
                raise ValidationError(
                    f"Order {ord_obj.order_number} is not eligible for shipment (status={ord_obj.status})."
                )
            total_load += compute_order_weight_kg(ord_obj)
            for item in ord_obj.items.all():
                pickups.append(
                    RouteStopInput(
                        order_id=ord_obj.pk,
                        stop_type=StopType.PICKUP,
                        label=f"{item.farmer.village}, {item.listing.district}",
                        lat=item.listing.latitude,
                        lon=item.listing.longitude,
                    )
                )
            deliveries.append(
                RouteStopInput(
                    order_id=ord_obj.pk,
                    stop_type=StopType.DELIVERY,
                    label=f"{ord_obj.delivery_district}, {ord_obj.delivery_state}",
                    lat=data.get("destination_lat"),
                    lon=data.get("destination_lon"),
                )
            )

        vehicle = None
        if data.get("vehicle_id"):
            vehicle = Vehicle.objects.filter(pk=data["vehicle_id"], is_active=True).first()
            if vehicle is None:
                raise ValidationError("Selected vehicle not found or inactive.")
            if total_load > vehicle.capacity_kg:
                raise ValidationError(
                    f"Total load ({total_load} kg) exceeds vehicle capacity ({vehicle.capacity_kg} kg)."
                )

        transporter = None
        if data.get("transporter_id"):
            transporter = TransporterProfile.objects.filter(pk=data["transporter_id"]).first()
        elif vehicle:
            transporter = vehicle.transporter

        ordered_stops, est_km, est_hours, route_method = plan_nearest_neighbor_route(
            pickups, deliveries
        )

        shipment = Shipment.objects.create(
            transporter=transporter,
            vehicle=vehicle,
            total_load_kg=total_load,
            status=ShipmentStatus.ASSIGNED,
            route_method=route_method,
            estimated_distance_km=est_km,
            estimated_duration_hours=est_hours,
        )
        shipment.orders.set(orders)

        for idx, stop in enumerate(ordered_stops, start=1):
            ShipmentStop.objects.create(
                shipment=shipment,
                order_id=stop.order_id,
                stop_type=stop.stop_type,
                sequence=idx,
                location_label=stop.label,
                latitude=stop.lat,
                longitude=stop.lon,
            )

        for ord_obj in orders:
            prev = ord_obj.status
            ord_obj.status = OrderStatus.LOGISTICS_ASSIGNED
            ord_obj.save(update_fields=["status", "updated_at"])
            OrderEvent.objects.create(
                order=ord_obj,
                actor=request.user,
                from_status=prev,
                to_status=OrderStatus.LOGISTICS_ASSIGNED,
                notes=f"Assigned to Shipment #{shipment.pk} ({route_method}).",
            )

        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="accept")
    def accept(self, request, pk=None):
        shipment = self.get_object()
        if request.user.role != UserRole.ADMIN and (
            not shipment.transporter or shipment.transporter.user != request.user
        ):
            raise PermissionDenied("Only the assigned transporter may accept this shipment.")
        if shipment.status != ShipmentStatus.ASSIGNED:
            raise ValidationError("Only ASSIGNED shipments can be accepted.")
        shipment.status = ShipmentStatus.ACCEPTED
        shipment.save(update_fields=["status", "updated_at"])
        return Response(ShipmentSerializer(shipment).data)

    @action(detail=True, methods=["post"], url_path="update-status")
    @transaction.atomic
    def update_status(self, request, pk=None):
        shipment = Shipment.objects.select_for_update().get(pk=self.get_object().pk)
        if request.user.role != UserRole.ADMIN and (
            not shipment.transporter or shipment.transporter.user != request.user
        ):
            raise PermissionDenied("Only the assigned transporter or admin may update status.")
        ser = ShipmentStatusUpdateSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        new_status = ser.validated_data["status"]

        shipment.status = new_status
        shipment.save(update_fields=["status", "updated_at"])
        target_order_status = (
            OrderStatus.PICKED_UP if new_status == "PICKED_UP" else OrderStatus.IN_TRANSIT
        )
        for ord_obj in shipment.orders.select_for_update().all():
            prev = ord_obj.status
            ord_obj.status = target_order_status
            ord_obj.save(update_fields=["status", "updated_at"])
            OrderEvent.objects.create(
                order=ord_obj,
                actor=request.user,
                from_status=prev,
                to_status=target_order_status,
                notes=f"Shipment #{shipment.pk} updated to {new_status}.",
            )
        return Response(ShipmentSerializer(shipment).data)

    @action(detail=True, methods=["post"], url_path="confirm-delivery")
    @transaction.atomic
    def confirm_delivery(self, request, pk=None):
        shipment = Shipment.objects.select_for_update().get(pk=self.get_object().pk)
        if shipment.status == ShipmentStatus.DELIVERED:
            raise ValidationError("Shipment already marked delivered.")

        ser = ConfirmDeliveryInputSerializer(data=request.data)
        ser.is_valid(raise_exception=True)

        now = timezone.now()
        DeliveryConfirmation.objects.create(
            shipment=shipment,
            confirmed_by=request.user,
            receiver_name=ser.validated_data["receiver_name"],
            delivered_at=now,
            notes=ser.validated_data.get("notes", ""),
        )
        shipment.status = ShipmentStatus.DELIVERED
        shipment.save(update_fields=["status", "updated_at"])

        for ord_obj in shipment.orders.select_for_update().all():
            prev = ord_obj.status
            ord_obj.status = OrderStatus.DELIVERED
            ord_obj.save(update_fields=["status", "updated_at"])
            OrderEvent.objects.create(
                order=ord_obj,
                actor=request.user,
                from_status=prev,
                to_status=OrderStatus.DELIVERED,
                notes=f"Delivery confirmed by {ser.validated_data['receiver_name']}.",
            )
        return Response(ShipmentSerializer(shipment).data)
