from django.urls import path

from .views import PriceAdvisorView

urlpatterns = [
    path("pricing/recommend/", PriceAdvisorView.as_view(), name="price-recommend"),
]
