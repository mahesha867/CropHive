from django.db import transaction
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from apps.core.models import AuditLog
from apps.orders.models import Order, OrderEvent, OrderStatus
from apps.users.models import UserRole

from .models import Payment, PaymentEvent, PaymentStatus
from .serializers import InitiatePaymentSerializer, PaymentSerializer


class PaymentViewSet(viewsets.ModelViewSet):
    """
    Simulated payment & settlement workflow.
    Settlement is strictly gated on OrderStatus.DELIVERED.
    """

    serializer_class = PaymentSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "post", "head", "options"]

    def get_queryset(self):
        user = self.request.user
        qs = Payment.objects.select_related("order__buyer__user").prefetch_related("events")
        if user.is_superuser or user.role == UserRole.ADMIN:
            return qs
        if user.role == UserRole.BUYER:
            return qs.filter(order__buyer__user=user)
        if user.role == UserRole.FARMER:
            return qs.filter(order__items__farmer__user=user).distinct()
        return qs.none()

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        ser = InitiatePaymentSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        idem = ser.validated_data.get("idempotency_key") or None
        if idem:
            existing = Payment.objects.filter(idempotency_key=idem).first()
            if existing:
                return Response(PaymentSerializer(existing).data, status=status.HTTP_200_OK)

        order = Order.objects.select_for_update().filter(
            pk=ser.validated_data["order_id"]
        ).first()
        if order is None:
            raise ValidationError("Order not found.")
        if request.user.role != UserRole.ADMIN and order.buyer.user != request.user:
            raise PermissionDenied("Only the buyer or admin may initiate payment.")
        if order.status in (OrderStatus.CANCELLED, OrderStatus.REJECTED, OrderStatus.PAYMENT_SETTLED):
            raise ValidationError(f"Order in status {order.status} cannot be paid.")

        payment = Payment.objects.create(
            order=order,
            amount=order.total_amount,
            idempotency_key=idem,
            status=PaymentStatus.CAPTURED,
            provider_mode="SIMULATED",
            is_simulated=True,
        )
        PaymentEvent.objects.create(
            payment=payment,
            event_type="CAPTURED_SANDBOX",
            notes="Simulated payment captured in sandbox.",
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"], url_path="settle")
    @transaction.atomic
    def settle(self, request, pk=None):
        payment = Payment.objects.select_for_update().get(pk=self.get_object().pk)
        if request.user.role not in (UserRole.ADMIN, UserRole.FPO_MANAGER, UserRole.BUYER):
            raise PermissionDenied("Not authorized to settle payment.")
        if payment.status != PaymentStatus.CAPTURED:
            raise ValidationError("Only CAPTURED payments can be settled.")

        order = Order.objects.select_for_update().get(pk=payment.order_id)
        if order.status != OrderStatus.DELIVERED:
            raise ValidationError(
                f"Cannot settle payment before delivery confirmation (order status={order.status})."
            )

        payment.status = PaymentStatus.SETTLED
        payment.save(update_fields=["status", "updated_at"])
        PaymentEvent.objects.create(
            payment=payment,
            event_type="SETTLED_SANDBOX",
            notes="Simulated settlement released after delivery verification.",
        )

        order.status = OrderStatus.PAYMENT_SETTLED
        order.save(update_fields=["status", "updated_at"])
        OrderEvent.objects.create(
            order=order,
            actor=request.user,
            from_status=OrderStatus.DELIVERED,
            to_status=OrderStatus.PAYMENT_SETTLED,
            notes=f"Payment {payment.transaction_reference} settled (SIMULATED).",
        )
        AuditLog.objects.create(
            actor=request.user,
            action="PAYMENT_SETTLED",
            target_model="Payment",
            target_id=str(payment.pk),
            details={"order_id": order.pk, "amount": str(payment.amount), "is_simulated": True},
        )
        return Response(PaymentSerializer(payment).data)

    @action(detail=True, methods=["post"], url_path="refund")
    @transaction.atomic
    def refund(self, request, pk=None):
        payment = Payment.objects.select_for_update().get(pk=self.get_object().pk)
        if request.user.role != UserRole.ADMIN:
            raise PermissionDenied("Only admins may issue refunds.")
        if payment.status != PaymentStatus.CAPTURED:
            raise ValidationError("Only CAPTURED payments can be refunded.")
        payment.status = PaymentStatus.REFUNDED
        payment.save(update_fields=["status", "updated_at"])
        PaymentEvent.objects.create(
            payment=payment, event_type="REFUNDED_SANDBOX", notes="Refunded in sandbox."
        )
        return Response(PaymentSerializer(payment).data)
