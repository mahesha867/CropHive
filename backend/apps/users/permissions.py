"""Role-based access control permissions for CropHive."""
from rest_framework.permissions import BasePermission

from .models import UserRole


class HasRole(BasePermission):
    """Base permission checking authenticated user's role against allowed_roles."""

    allowed_roles: tuple[str, ...] = ()

    def has_permission(self, request, view) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if user.is_superuser or user.role == UserRole.ADMIN:
            return True
        return user.role in self.allowed_roles


class IsFarmer(HasRole):
    allowed_roles = (UserRole.FARMER,)


class IsFPOManager(HasRole):
    allowed_roles = (UserRole.FPO_MANAGER,)


class IsBuyer(HasRole):
    allowed_roles = (UserRole.BUYER,)


class IsTransporter(HasRole):
    allowed_roles = (UserRole.TRANSPORTER,)


class IsAdminRole(HasRole):
    allowed_roles = (UserRole.ADMIN,)
