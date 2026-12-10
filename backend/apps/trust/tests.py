from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.buyers.models import BuyerProfile, BuyerType
from apps.core.models import AuditLog
from apps.farmers.models import FarmerProfile
from apps.orders.models import Order, OrderStatus
from apps.services.models import CreditStatus, StorageFacility
from apps.trust.models import DisputeStatus, Notification
from apps.users.models import UserRole

User = get_user_model()


class TrustDisputesAndServicesTests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_user(
            username="tr_admin", password="StrongPassword123!", role=UserRole.ADMIN
        )
        self.buyer_user = User.objects.create_user(
            username="tr_buyer", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.buyer = BuyerProfile.objects.create(
            user=self.buyer_user,
            buyer_type=BuyerType.CONSUMER,
            district="Chennai",
            state="Tamil Nadu",
            delivery_address="Chennai",
        )
        self.farmer_user = User.objects.create_user(
            username="tr_farmer", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.farmer = FarmerProfile.objects.create(
            user=self.farmer_user, village="V1", district="Thanjavur", state="Tamil Nadu"
        )
        self.order = Order.objects.create(
            buyer=self.buyer,
            status=OrderStatus.DELIVERED,
            total_amount=Decimal("1000.00"),
            delivery_address="Chennai",
            delivery_district="Chennai",
            delivery_state="Tamil Nadu",
        )

    def test_e2e_scenario_e_dispute_resolution_audit_and_rating_gate(self):
        # Completed order can be rated
        self.client.force_authenticate(user=self.buyer_user)
        rate_res = self.client.post(
            reverse("rating-list"),
            {"order": self.order.pk, "ratee": self.farmer_user.pk, "score": 5, "comment": "Fresh"},
        )
        self.assertEqual(rate_res.status_code, status.HTTP_201_CREATED)

        # Buyer opens dispute -> order moves to DISPUTED
        disp_res = self.client.post(
            reverse("dispute-list"),
            {"order": self.order.pk, "reason": "Partial crate damage"},
        )
        self.assertEqual(disp_res.status_code, status.HTTP_201_CREATED)
        dispute_id = disp_res.data["id"]

        # Non-admin cannot resolve dispute
        non_admin_res = self.client.post(
            reverse("dispute-resolve", args=[dispute_id]),
            {"status": DisputeStatus.RESOLVED, "resolution_notes": "Self approve"},
        )
        self.assertEqual(non_admin_res.status_code, status.HTTP_403_FORBIDDEN)

        # Admin resolves dispute -> AuditLog + Notification created
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(
            reverse("dispute-resolve", args=[dispute_id]),
            {"status": DisputeStatus.RESOLVED, "resolution_notes": "Partial refund approved."},
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["status"], DisputeStatus.RESOLVED)
        self.assertTrue(
            AuditLog.objects.filter(action="DISPUTE_RESOLVED", target_id=str(dispute_id)).exists()
        )
        self.assertTrue(Notification.objects.filter(user=self.buyer_user).exists())

    def test_cold_storage_reservation_and_credit_application(self):
        facility = StorageFacility.objects.create(
            name="Demo Cold Hub",
            district="Thanjavur",
            state="Tamil Nadu",
            supported_crops="Tomato",
            total_capacity_kg=Decimal("1000.00"),
            available_capacity_kg=Decimal("1000.00"),
            charge_per_kg_per_day=Decimal("0.40"),
            is_demo_partner=True,
        )
        self.client.force_authenticate(user=self.farmer_user)
        res = self.client.post(
            reverse("storage-reservation-list"),
            {
                "facility": facility.pk,
                "crop_name": "Tomato",
                "quantity_kg": "300.00",
                "start_date": str(date.today()),
                "end_date": str(date.today() + timedelta(days=7)),
            },
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        facility.refresh_from_db()
        self.assertEqual(facility.available_capacity_kg, Decimal("700.00"))

        cred_res = self.client.post(
            reverse("credit-application-list"),
            {"requested_amount": "15000.00", "purpose": "Drip irrigation"},
        )
        self.assertEqual(cred_res.status_code, status.HTTP_201_CREATED)
        self.assertTrue(cred_res.data["is_simulated"])
        sub_res = self.client.post(
            reverse("credit-application-submit", args=[cred_res.data["id"]])
        )
        self.assertEqual(sub_res.status_code, status.HTTP_200_OK)
        self.assertEqual(sub_res.data["status"], CreditStatus.SUBMITTED)
