import django_filters

from .models import CropListing


class CropListingFilter(django_filters.FilterSet):
    category = django_filters.NumberFilter(field_name="crop__category_id")
    crop = django_filters.NumberFilter(field_name="crop_id")
    district = django_filters.CharFilter(field_name="district", lookup_expr="icontains")
    state = django_filters.CharFilter(field_name="state", lookup_expr="icontains")
    quality_grade = django_filters.CharFilter(field_name="quality_grade")
    min_price = django_filters.NumberFilter(
        field_name="expected_price_per_unit", lookup_expr="gte"
    )
    max_price = django_filters.NumberFilter(
        field_name="expected_price_per_unit", lookup_expr="lte"
    )
    min_quantity = django_filters.NumberFilter(
        field_name="quantity_available", lookup_expr="gte"
    )
    available_before = django_filters.DateFilter(
        field_name="available_from", lookup_expr="lte"
    )
    status = django_filters.CharFilter(field_name="status")

    class Meta:
        model = CropListing
        fields = [
            "category",
            "crop",
            "district",
            "state",
            "quality_grade",
            "min_price",
            "max_price",
            "min_quantity",
            "available_before",
            "status",
        ]
