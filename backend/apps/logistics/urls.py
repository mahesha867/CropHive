from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ShipmentViewSet, TransporterProfileViewSet, VehicleViewSet

router = DefaultRouter()
router.register("transporters", TransporterProfileViewSet, basename="transporter")
router.register("vehicles", VehicleViewSet, basename="vehicle")
router.register("shipments", ShipmentViewSet, basename="shipment")

urlpatterns = [
    path("", include(router.urls)),
]
