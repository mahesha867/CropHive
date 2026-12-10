from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import BuyerProfileViewSet

router = DefaultRouter()
router.register("buyers", BuyerProfileViewSet, basename="buyer-profile")

urlpatterns = [
    path("", include(router.urls)),
]
