from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.buyers.models import BuyerProfile, BuyerType
from apps.crops.models import Crop, CropCategory, CropListing, ListingStatus, MeasurementUnit
from apps.farmers.models import FPO, FarmerProfile, FpoMembership, VerificationStatus
from apps.logistics.models import ShipmentStatus, TransporterProfile, Vehicle
from apps.orders.models import OrderStatus
from apps.payments.models import PaymentStatus
from apps.quality.models import VerificationOutcome
from apps.users.models import UserRole

User = get_user_model()


class ScenarioCPaymentSettlementTests(APITestCase):
    def setUp(self):
        self.farmer_user = User.objects.create_user(
            username="pay_farmer", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.farmer = FarmerProfile.objects.create(
            user=self.farmer_user, village="V1", district="Thanjavur", state="Tamil Nadu"
        )
        self.fpo_user = User.objects.create_user(
            username="pay_fpo", password="StrongPassword123!", role=UserRole.FPO_MANAGER
        )
        self.fpo = FPO.objects.create(
            name="Pay FPO",
            registration_number="TN-PAY-01",
            manager=self.fpo_user,
            district="Thanjavur",
            state="Tamil Nadu",
            contact_phone="9777777777",
        )
        FpoMembership.objects.create(
            farmer=self.farmer, fpo=self.fpo, status=VerificationStatus.VERIFIED
        )
        self.buyer_user = User.objects.create_user(
            username="pay_buyer", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.buyer = BuyerProfile.objects.create(
            user=self.buyer_user,
            buyer_type=BuyerType.RETAILER,
            district="Chennai",
            state="Tamil Nadu",
            delivery_address="Chennai",
        )
        self.transporter_user = User.objects.create_user(
            username="pay_trans", password="StrongPassword123!", role=UserRole.TRANSPORTER
        )
        self.transporter = TransporterProfile.objects.create(
            user=self.transporter_user,
            license_number="TN-TR-01",
            base_district="Thanjavur",
            base_state="Tamil Nadu",
        )
        self.vehicle = Vehicle.objects.create(
            transporter=self.transporter,
            registration_number="TN49ZZ0001",
            vehicle_type="Truck",
            capacity_kg=Decimal("2000.00"),
        )
        cat = CropCategory.objects.create(name="Veg", slug="veg")
        crop = Crop.objects.create(category=cat, name="Tomato", default_unit=MeasurementUnit.KG)
        self.listing = CropListing.objects.create(
            farmer=self.farmer,
            crop=crop,
            quantity_total=Decimal("200.00"),
            quantity_available=Decimal("200.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("25.00"),
            harvest_date=date.today(),
            available_from=date.today(),
            district="Thanjavur",
            state="Tamil Nadu",
            status=ListingStatus.ACTIVE,
        )

    def test_e2e_scenario_c_order_verify_ship_deliver_settle(self):
        # 1. Buyer places order
        self.client.force_authenticate(user=self.buyer_user)
        ord_res = self.client.post(
            reverse("order-list"),
            {"items": [{"listing_id": self.listing.pk, "quantity": "100.00"}]},
            format="json",
        )
        self.assertEqual(ord_res.status_code, status.HTTP_201_CREATED)
        order_id = ord_res.data["id"]

        # 2. Buyer initiates simulated payment
        pay_res = self.client.post(
            reverse("payment-list"),
            {"order_id": order_id, "idempotency_key": "pay-idem-1"},
        )
        self.assertEqual(pay_res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(pay_res.data["is_simulated"])
        payment_id = pay_res.data["id"]

        # Settlement BEFORE delivery must fail
        early_settle = self.client.post(reverse("payment-settle", args=[payment_id]))
        self.assertEqual(early_settle.status_code, status.HTTP_400_BAD_REQUEST)

        # 3. FPO verifies quality & assigns shipment
        self.client.force_authenticate(user=self.fpo_user)
        self.client.post(
            reverse("quality-verification-list"),
            {
                "listing": self.listing.pk,
                "checklist_scores": {"Freshness": 5},
                "quality_grade": "A",
                "outcome": VerificationOutcome.VERIFIED,
            },
            format="json",
        )
        ship_res = self.client.post(
            reverse("shipment-list"),
            {"order_ids": [order_id], "vehicle_id": self.vehicle.pk},
            format="json",
        )
        self.assertEqual(ship_res.status_code, status.HTTP_201_CREATED)
        shipment_id = ship_res.data["id"]

        # 4. Transporter delivers
        self.client.force_authenticate(user=self.transporter_user)
        self.client.post(reverse("shipment-accept", args=[shipment_id]))
        self.client.post(
            reverse("shipment-update-status", args=[shipment_id]),
            {"status": ShipmentStatus.PICKED_UP},
        )
        self.client.post(
            reverse("shipment-confirm-delivery", args=[shipment_id]),
            {"receiver_name": "Buyer Dock"},
        )

        # 5. Now settlement succeeds and transitions order to PAYMENT_SETTLED
        self.client.force_authenticate(user=self.buyer_user)
        settle_res = self.client.post(reverse("payment-settle", args=[payment_id]))
        self.assertEqual(settle_res.status_code, status.HTTP_200_OK)
        self.assertEqual(settle_res.data["status"], PaymentStatus.SETTLED)

        ord_detail = self.client.get(reverse("order-detail", args=[order_id]))
        self.assertEqual(ord_detail.data["status"], OrderStatus.PAYMENT_SETTLED)
