from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.crops.models import Crop, CropCategory, MeasurementUnit, PriceReference, QualityGrade
from apps.pricing.calculator import calculate_recommended_price


class PricingAdvisorTests(APITestCase):
    def setUp(self):
        self.cat = CropCategory.objects.create(name="Grains", slug="grains")
        self.paddy = Crop.objects.create(
            category=self.cat,
            name="Paddy",
            default_unit=MeasurementUnit.QUINTAL,
            has_msp=True,
        )
        self.tomato = Crop.objects.create(
            category=self.cat,
            name="Tomato",
            default_unit=MeasurementUnit.KG,
            has_msp=False,
        )
        PriceReference.objects.create(
            crop=self.paddy,
            market_name="Thanjavur Mandi",
            district="Thanjavur",
            state="Tamil Nadu",
            unit=MeasurementUnit.QUINTAL,
            min_price=Decimal("2100.00"),
            max_price=Decimal("2400.00"),
            modal_price=Decimal("2320.00"),
            msp_price=Decimal("2300.00"),
            recorded_at=timezone.now(),
            is_simulated=True,
        )
        PriceReference.objects.create(
            crop=self.tomato,
            market_name="Koyambedu Mandi",
            district="Chennai",
            state="Tamil Nadu",
            unit=MeasurementUnit.KG,
            min_price=Decimal("18.00"),
            max_price=Decimal("26.00"),
            modal_price=Decimal("22.00"),
            msp_price=None,
            recorded_at=timezone.now(),
            is_simulated=True,
        )

    def test_independent_price_calculation_with_msp_floor(self):
        res = calculate_recommended_price(
            crop=self.paddy,
            quality_grade=QualityGrade.B,
            unit=MeasurementUnit.QUINTAL,
            state="Tamil Nadu",
            distance_km=Decimal("100"),
        )
        self.assertIsNotNone(res)
        # Mandi=2320, Grade B=1.00 -> 2320; ops=58.00; transport=(0.5+1.5)*100=200
        # Raw floor = 2320 - 58 - 100 = 2162, clamped up to MSP 2300.00!
        self.assertEqual(res.msp_price, Decimal("2300.00"))
        self.assertEqual(res.recommended_farmer_floor_price, Decimal("2300.00"))

    def test_scenario_d_api_returns_transparent_breakdown_without_inventing_msp(self):
        res = self.client.post(
            reverse("price-recommend"),
            {
                "crop": self.tomato.pk,
                "quality_grade": QualityGrade.A,
                "unit": MeasurementUnit.KG,
                "state": "Tamil Nadu",
                "distance_km": "40.00",
            },
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIsNone(res.data["msp_price"])
        self.assertTrue(res.data["is_simulated"])
        self.assertTrue(res.data["is_estimated"])
        self.assertIn("explanation", res.data)
