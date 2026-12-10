from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FPOViewSet, FarmerProfileViewSet, FpoMembershipViewSet

router = DefaultRouter()
router.register("fpos", FPOViewSet, basename="fpo")
router.register("farmers", FarmerProfileViewSet, basename="farmer-profile")
router.register("fpo-memberships", FpoMembershipViewSet, basename="fpo-membership")

urlpatterns = [
    path("", include(router.urls)),
]
