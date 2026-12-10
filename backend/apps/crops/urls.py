from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CropCategoryViewSet,
    CropListingViewSet,
    CropViewSet,
    PriceReferenceViewSet,
)

router = DefaultRouter()
router.register("crop-categories", CropCategoryViewSet, basename="crop-category")
router.register("crops", CropViewSet, basename="crop")
router.register("price-references", PriceReferenceViewSet, basename="price-reference")
router.register("listings", CropListingViewSet, basename="crop-listing")

urlpatterns = [
    path("", include(router.urls)),
]
