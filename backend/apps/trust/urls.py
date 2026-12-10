from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import DisputeViewSet, NotificationViewSet, RatingViewSet

router = DefaultRouter()
router.register("ratings", RatingViewSet, basename="rating")
router.register("disputes", DisputeViewSet, basename="dispute")
router.register("notifications", NotificationViewSet, basename="notification")

urlpatterns = [
    path("", include(router.urls)),
]
