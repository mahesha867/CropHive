from django.contrib.auth import get_user_model
from rest_framework import generics, viewsets
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.core.models import AuditLog

from .permissions import IsAdminRole
from .serializers import AdminUserManageSerializer, RegisterSerializer, UserSerializer

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Public registration for Farmer, FPO Manager, Buyer, and Transporter roles."""

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes = []


class CurrentUserView(generics.RetrieveUpdateAPIView):
    """Retrieve or update the authenticated user's own account details."""

    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user


class AdminUserViewSet(viewsets.ModelViewSet):
    """Admin-only user & role management with audit logging."""

    queryset = User.objects.all().order_by("-date_joined")
    serializer_class = AdminUserManageSerializer
    permission_classes = [IsAdminRole]

    def perform_update(self, serializer):
        instance = serializer.save()
        AuditLog.objects.create(
            actor=self.request.user,
            action="USER_UPDATED_BY_ADMIN",
            target_model="User",
            target_id=str(instance.pk),
            details={"role": instance.role, "is_verified": instance.is_verified, "is_active": instance.is_active},
        )
