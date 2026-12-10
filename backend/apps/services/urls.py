from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CreditApplicationViewSet,
    StorageFacilityViewSet,
    StorageReservationViewSet,
)

router = DefaultRouter()
router.register("storage-facilities", StorageFacilityViewSet, basename="storage-facility")
router.register("storage-reservations", StorageReservationViewSet, basename="storage-reservation")
router.register("credit-applications", CreditApplicationViewSet, basename="credit-application")

urlpatterns = [
    path("", include(router.urls)),
]
