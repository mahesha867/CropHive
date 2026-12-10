from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import QualityChecklistViewSet, QualityVerificationViewSet

router = DefaultRouter()
router.register("quality-checklists", QualityChecklistViewSet, basename="quality-checklist")
router.register("quality-verifications", QualityVerificationViewSet, basename="quality-verification")

urlpatterns = [
    path("", include(router.urls)),
]
