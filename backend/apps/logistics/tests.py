from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.buyers.models import BuyerProfile, BuyerType
from apps.crops.models import Crop, CropCategory, CropListing, ListingStatus, MeasurementUnit
from apps.farmers.models import FarmerProfile
from apps.logistics.models import RouteMethod, ShipmentStatus, TransporterProfile, Vehicle
from apps.orders.models import Order, OrderItem, OrderStatus
from apps.users.models import UserRole

User = get_user_model()


class LogisticsRoutingAndDeliveryTests(APITestCase):
    def setUp(self):
        self.fpo_user = User.objects.create_user(
            username="log_fpo", password="StrongPassword123!", role=UserRole.FPO_MANAGER
        )
        self.transporter_user = User.objects.create_user(
            username="log_transporter", password="StrongPassword123!", role=UserRole.TRANSPORTER
        )
        self.transporter = TransporterProfile.objects.create(
            user=self.transporter_user,
            company_name="Cauvery Agri Logistics",
            license_number="TN-49-2026-1001",
            base_district="Thanjavur",
            base_state="Tamil Nadu",
        )
        self.small_vehicle = Vehicle.objects.create(
            transporter=self.transporter,
            registration_number="TN49AB1234",
            vehicle_type="Mini Truck",
            capacity_kg=Decimal("500.00"),
        )
        self.large_vehicle = Vehicle.objects.create(
            transporter=self.transporter,
            registration_number="TN49XY9999",
            vehicle_type="Eicher 10T",
            capacity_kg=Decimal("5000.00"),
        )

        self.f1_user = User.objects.create_user(
            username="log_f1", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.f1 = FarmerProfile.objects.create(
            user=self.f1_user,
            village="Orathanadu",
            district="Thanjavur",
            state="Tamil Nadu",
            location_consent=True,
            latitude=Decimal("10.623000"),
            longitude=Decimal("79.261000"),
        )
        self.buyer_user = User.objects.create_user(
            username="log_buyer", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.buyer = BuyerProfile.objects.create(
            user=self.buyer_user,
            buyer_type=BuyerType.RETAILER,
            district="Chennai",
            state="Tamil Nadu",
            delivery_address="Koyambedu, Chennai",
        )
        self.cat = CropCategory.objects.create(name="Vegetables", slug="veg")
        self.crop = Crop.objects.create(
            category=self.cat, name="Tomato", default_unit=MeasurementUnit.KG
        )
        self.listing = CropListing.objects.create(
            farmer=self.f1,
            crop=self.crop,
            quantity_total=Decimal("1000.00"),
            quantity_available=Decimal("200.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("20.00"),
            harvest_date=date.today(),
            available_from=date.today(),
            district="Thanjavur",
            state="Tamil Nadu",
            latitude=Decimal("10.623000"),
            longitude=Decimal("79.261000"),
            status=ListingStatus.PARTIALLY_SOLD,
        )
        self.order = Order.objects.create(
            buyer=self.buyer,
            status=OrderStatus.CONFIRMED,
            total_amount=Decimal("16000.00"),
            delivery_address="Koyambedu, Chennai",
            delivery_district="Chennai",
            delivery_state="Tamil Nadu",
        )
        OrderItem.objects.create(
            order=self.order,
            listing=self.listing,
            farmer=self.f1,
            quantity=Decimal("800.00"),
            unit_price=Decimal("20.00"),
            line_total=Decimal("16000.00"),
        )

    def test_capacity_limit_enforced_and_calculated_delivery_flow(self):
        self.client.force_authenticate(user=self.fpo_user)

        # 800 kg order exceeds 500 kg mini truck -> 400
        overload_res = self.client.post(
            reverse("shipment-list"),
            {
                "order_ids": [self.order.pk],
                "vehicle_id": self.small_vehicle.pk,
                "destination_lat": "13.082700",
                "destination_lon": "80.270700",
            },
            format="json",
        )
        self.assertEqual(overload_res.status_code, status.HTTP_400_BAD_REQUEST)

        # Assign to 5000 kg vehicle with GPS -> CALCULATED route
        ship_res = self.client.post(
            reverse("shipment-list"),
            {
                "order_ids": [self.order.pk],
                "vehicle_id": self.large_vehicle.pk,
                "destination_lat": "13.082700",
                "destination_lon": "80.270700",
            },
            format="json",
        )
        self.assertEqual(ship_res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(ship_res.data["route_method"], RouteMethod.CALCULATED)
        self.assertEqual(len(ship_res.data["stops"]), 2)
        shipment_id = ship_res.data["id"]

        # Transporter accepts, picks up, and confirms delivery
        self.client.force_authenticate(user=self.transporter_user)
        self.assertEqual(
            self.client.post(reverse("shipment-accept", args=[shipment_id])).status_code,
            status.HTTP_200_OK,
        )
        self.assertEqual(
            self.client.post(
                reverse("shipment-update-status", args=[shipment_id]),
                {"status": ShipmentStatus.PICKED_UP},
            ).status_code,
            status.HTTP_200_OK,
        )
        deliv_res = self.client.post(
            reverse("shipment-confirm-delivery", args=[shipment_id]),
            {"receiver_name": "Koyambedu Dock Supervisor", "notes": "All crates intact"},
        )
        self.assertEqual(deliv_res.status_code, status.HTTP_200_OK)
        self.assertEqual(deliv_res.data["status"], ShipmentStatus.DELIVERED)

        self.order.refresh_from_db()
        self.assertEqual(self.order.status, OrderStatus.DELIVERED)
