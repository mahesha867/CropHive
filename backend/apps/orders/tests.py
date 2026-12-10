from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.buyers.models import BuyerProfile, BuyerType
from apps.crops.models import Crop, CropCategory, CropListing, ListingStatus, MeasurementUnit
from apps.farmers.models import FPO, FarmerProfile, FpoMembership, VerificationStatus
from apps.orders.models import OrderStatus
from apps.quality.models import QualityChecklist, VerificationOutcome
from apps.users.models import UserRole

User = get_user_model()


class OrderAndQualityWorkflowTests(APITestCase):
    def setUp(self):
        self.farmer_user = User.objects.create_user(
            username="ord_farmer", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.farmer = FarmerProfile.objects.create(
            user=self.farmer_user, village="V1", district="Thanjavur", state="Tamil Nadu"
        )
        self.fpo_user = User.objects.create_user(
            username="ord_fpo", password="StrongPassword123!", role=UserRole.FPO_MANAGER
        )
        self.other_fpo_user = User.objects.create_user(
            username="other_fpo", password="StrongPassword123!", role=UserRole.FPO_MANAGER
        )
        self.fpo = FPO.objects.create(
            name="Delta FPO",
            registration_number="TN-ORD-01",
            manager=self.fpo_user,
            district="Thanjavur",
            state="Tamil Nadu",
            contact_phone="9999999999",
        )
        FpoMembership.objects.create(
            farmer=self.farmer, fpo=self.fpo, status=VerificationStatus.VERIFIED
        )

        self.buyer_user = User.objects.create_user(
            username="ord_buyer", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.buyer = BuyerProfile.objects.create(
            user=self.buyer_user,
            buyer_type=BuyerType.RETAILER,
            organization_name="Test Mart",
            district="Chennai",
            state="Tamil Nadu",
            delivery_address="Koyambedu, Chennai",
        )

        self.cat = CropCategory.objects.create(name="Vegetables", slug="veg")
        QualityChecklist.objects.create(
            category=self.cat,
            criteria=["Freshness", "Size", "Blemish", "Cleanliness", "Maturity"],
        )
        self.crop = Crop.objects.create(
            category=self.cat, name="Tomato", default_unit=MeasurementUnit.KG
        )

    def test_e2e_scenario_a_listing_verify_order_and_oversell_prevention(self):
        # 1. Farmer creates listing (DRAFT) and submits for verification
        self.client.force_authenticate(user=self.farmer_user)
        today = date.today()
        create_res = self.client.post(
            reverse("crop-listing-list"),
            {
                "crop": self.crop.pk,
                "variety": "Nattu",
                "quantity_total": "100.00",
                "unit": MeasurementUnit.KG,
                "expected_price_per_unit": "22.00",
                "harvest_date": str(today - timedelta(days=1)),
                "available_from": str(today),
                "district": "Thanjavur",
                "state": "Tamil Nadu",
            },
        )
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        listing_id = create_res.data["id"]

        self.client.post(reverse("crop-listing-submit-for-verification", args=[listing_id]))

        # 2. Unrelated FPO cannot verify this farmer's listing
        self.client.force_authenticate(user=self.other_fpo_user)
        unauth_verify = self.client.post(
            reverse("quality-verification-list"),
            {
                "listing": listing_id,
                "checklist_scores": {"Freshness": 5, "Size": 4, "Blemish": 5, "Cleanliness": 5, "Maturity": 4},
                "quality_grade": "A",
                "outcome": VerificationOutcome.VERIFIED,
            },
            format="json",
        )
        self.assertEqual(unauth_verify.status_code, status.HTTP_403_FORBIDDEN)

        # 3. Farmer's FPO verifies listing -> becomes ACTIVE with Grade A
        self.client.force_authenticate(user=self.fpo_user)
        verify_res = self.client.post(
            reverse("quality-verification-list"),
            {
                "listing": listing_id,
                "checklist_scores": {"Freshness": 5, "Size": 4, "Blemish": 5, "Cleanliness": 5, "Maturity": 4},
                "quality_grade": "A",
                "outcome": VerificationOutcome.VERIFIED,
                "remarks": "Clean lot",
            },
            format="json",
        )
        self.assertEqual(verify_res.status_code, status.HTTP_201_CREATED)

        # 4. Buyer discovers active listing and places partial order (60 kg)
        self.client.force_authenticate(user=self.buyer_user)
        order_res = self.client.post(
            reverse("order-list"),
            {
                "items": [{"listing_id": listing_id, "quantity": "60.00"}],
                "idempotency_key": "idem-scenario-a-1",
            },
            format="json",
        )
        self.assertEqual(order_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(order_res.data["total_amount"], "1320.00")
        order_id = order_res.data["id"]

        # Duplicate idempotency key returns existing order without double-deducting
        dup_res = self.client.post(
            reverse("order-list"),
            {
                "items": [{"listing_id": listing_id, "quantity": "60.00"}],
                "idempotency_key": "idem-scenario-a-1",
            },
            format="json",
        )
        self.assertEqual(dup_res.status_code, status.HTTP_200_OK)
        self.assertEqual(dup_res.data["id"], order_id)

        # 5. Oversell attempt (50 kg when only 40 kg remain) -> 400
        oversell_res = self.client.post(
            reverse("order-list"),
            {"items": [{"listing_id": listing_id, "quantity": "50.00"}]},
            format="json",
        )
        self.assertEqual(oversell_res.status_code, status.HTTP_400_BAD_REQUEST)

        # 6. Invalid order transition (CREATED -> DELIVERED) rejected
        bad_trans = self.client.post(
            reverse("order-transition", args=[order_id]),
            {"to_status": OrderStatus.DELIVERED},
        )
        self.assertEqual(bad_trans.status_code, status.HTTP_400_BAD_REQUEST)

        # 7. Buyer cancels order -> inventory (60 kg) is restored to 100 kg
        cancel_res = self.client.post(
            reverse("order-transition", args=[order_id]),
            {"to_status": OrderStatus.CANCELLED, "notes": "Changed schedule"},
        )
        self.assertEqual(cancel_res.status_code, status.HTTP_200_OK)
        listing = CropListing.objects.get(pk=listing_id)
        self.assertEqual(listing.quantity_available, Decimal("100.00"))
        self.assertEqual(listing.status, ListingStatus.ACTIVE)
