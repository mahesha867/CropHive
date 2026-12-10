from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.aggregation.models import AggregationStatus
from apps.buyers.models import BuyerProfile, BuyerType
from apps.crops.models import Crop, CropCategory, CropListing, ListingStatus, MeasurementUnit, QualityGrade
from apps.farmers.models import FPO, FarmerProfile
from apps.users.models import UserRole

User = get_user_model()


class AggregationWorkflowTests(APITestCase):
    def setUp(self):
        self.fpo_user = User.objects.create_user(
            username="agg_fpo", password="StrongPassword123!", role=UserRole.FPO_MANAGER
        )
        self.fpo = FPO.objects.create(
            name="Agg FPO",
            registration_number="TN-AGG-01",
            manager=self.fpo_user,
            district="Thanjavur",
            state="Tamil Nadu",
            contact_phone="9888888888",
        )
        self.f1_user = User.objects.create_user(
            username="agg_f1", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.f2_user = User.objects.create_user(
            username="agg_f2", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.f1 = FarmerProfile.objects.create(
            user=self.f1_user, village="V1", district="Thanjavur", state="Tamil Nadu"
        )
        self.f2 = FarmerProfile.objects.create(
            user=self.f2_user, village="V2", district="Thanjavur", state="Tamil Nadu"
        )
        self.buyer_user = User.objects.create_user(
            username="agg_buyer", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.buyer = BuyerProfile.objects.create(
            user=self.buyer_user,
            buyer_type=BuyerType.INSTITUTIONAL,
            organization_name="Hostel Mess Co",
            district="Chennai",
            state="Tamil Nadu",
            delivery_address="Guindy, Chennai",
        )
        self.cat = CropCategory.objects.create(name="Vegetables", slug="vegetables")
        self.tomato = Crop.objects.create(
            category=self.cat, name="Tomato", default_unit=MeasurementUnit.KG
        )
        today = date.today()
        self.l1 = CropListing.objects.create(
            farmer=self.f1,
            crop=self.tomato,
            quantity_total=Decimal("300.00"),
            quantity_available=Decimal("300.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("20.00"),
            harvest_date=today,
            available_from=today,
            district="Thanjavur",
            state="Tamil Nadu",
            quality_grade=QualityGrade.A,
            status=ListingStatus.ACTIVE,
        )
        self.l2 = CropListing.objects.create(
            farmer=self.f2,
            crop=self.tomato,
            quantity_total=Decimal("250.00"),
            quantity_available=Decimal("250.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("21.00"),
            harvest_date=today,
            available_from=today,
            district="Thanjavur",
            state="Tamil Nadu",
            quality_grade=QualityGrade.A,
            status=ListingStatus.ACTIVE,
        )
        self.incompatible = CropListing.objects.create(
            farmer=self.f2,
            crop=self.tomato,
            quantity_total=Decimal("100.00"),
            quantity_available=Decimal("100.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("15.00"),
            harvest_date=today,
            available_from=today,
            district="Thanjavur",
            state="Tamil Nadu",
            quality_grade=QualityGrade.C,
            status=ListingStatus.ACTIVE,
        )

    def test_e2e_scenario_b_multi_farmer_aggregation_and_incompatible_rejection(self):
        self.client.force_authenticate(user=self.fpo_user)
        agg_res = self.client.post(
            reverse("aggregation-list"),
            {
                "title": "Chennai Institutional 500kg Tomato Lot",
                "fpo": self.fpo.pk,
                "buyer": self.buyer.pk,
                "crop": self.tomato.pk,
                "quality_grade": QualityGrade.A,
                "unit": MeasurementUnit.KG,
                "target_quantity": "500.00",
                "destination_district": "Chennai",
                "destination_state": "Tamil Nadu",
                "delivery_window_end": str(date.today() + timedelta(days=5)),
            },
        )
        self.assertEqual(agg_res.status_code, status.HTTP_201_CREATED)
        agg_id = agg_res.data["id"]

        # Incompatible Grade C listing rejected
        bad_res = self.client.post(
            reverse("aggregation-contribute", args=[agg_id]),
            {"listing_id": self.incompatible.pk, "quantity_contributed": "100.00"},
        )
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Farmer 1 & Farmer 2 contribute compatible Grade A lots (300 + 200 = 500)
        self.client.force_authenticate(user=self.f1_user)
        c1 = self.client.post(
            reverse("aggregation-contribute", args=[agg_id]),
            {"listing_id": self.l1.pk, "quantity_contributed": "300.00"},
        )
        self.assertEqual(c1.status_code, status.HTTP_200_OK)

        self.client.force_authenticate(user=self.f2_user)
        c2 = self.client.post(
            reverse("aggregation-contribute", args=[agg_id]),
            {"listing_id": self.l2.pk, "quantity_contributed": "200.00"},
        )
        self.assertEqual(c2.status_code, status.HTTP_200_OK)
        self.assertEqual(c2.data["status"], AggregationStatus.READY_FOR_REVIEW)

        # FPO approves and fulfills into a single bulk order
        self.client.force_authenticate(user=self.fpo_user)
        app_res = self.client.post(reverse("aggregation-approve", args=[agg_id]))
        self.assertEqual(app_res.status_code, status.HTTP_200_OK)

        ful_res = self.client.post(reverse("aggregation-fulfill", args=[agg_id]))
        self.assertEqual(ful_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(ful_res.data["items"]), 2)
        self.assertEqual(ful_res.data["total_amount"], "10200.00")

        self.l1.refresh_from_db()
        self.l2.refresh_from_db()
        self.assertEqual(self.l1.quantity_available, Decimal("0.00"))
        self.assertEqual(self.l2.quantity_available, Decimal("50.00"))
