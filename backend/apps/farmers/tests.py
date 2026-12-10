from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.farmers.models import FPO, FarmerProfile, FpoMembership, VerificationStatus
from apps.users.models import UserRole

User = get_user_model()


class FarmerAndFPOBoundaryTests(APITestCase):
    def setUp(self):
        self.farmer1 = User.objects.create_user(
            username="farmer1", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.farmer2 = User.objects.create_user(
            username="farmer2", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.fpo_mgr1 = User.objects.create_user(
            username="fpo1", password="StrongPassword123!", role=UserRole.FPO_MANAGER
        )
        self.fpo_mgr2 = User.objects.create_user(
            username="fpo2", password="StrongPassword123!", role=UserRole.FPO_MANAGER
        )
        self.buyer = User.objects.create_user(
            username="buyer1", password="StrongPassword123!", role=UserRole.BUYER
        )

        self.fpo1 = FPO.objects.create(
            name="Kaveri FPO",
            registration_number="TN-FPO-001",
            manager=self.fpo_mgr1,
            district="Thanjavur",
            state="Tamil Nadu",
            contact_phone="9000000001",
        )
        self.fpo2 = FPO.objects.create(
            name="Madurai FPO",
            registration_number="TN-FPO-002",
            manager=self.fpo_mgr2,
            district="Madurai",
            state="Tamil Nadu",
            contact_phone="9000000002",
        )

    def test_location_requires_consent(self):
        self.client.force_authenticate(user=self.farmer1)
        res = self.client.post(
            reverse("farmer-profile-list"),
            {
                "village": "Orathanadu",
                "district": "Thanjavur",
                "state": "Tamil Nadu",
                "farm_size_acres": "2.50",
                "location_consent": False,
                "latitude": "10.620000",
                "longitude": "79.260000",
            },
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_buyer_cannot_create_farmer_profile(self):
        self.client.force_authenticate(user=self.buyer)
        res = self.client.post(
            reverse("farmer-profile-list"),
            {
                "village": "Test",
                "district": "Thanjavur",
                "state": "Tamil Nadu",
            },
        )
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_fpo_manager_only_sees_and_verifies_own_fpo_farmers(self):
        fp1 = FarmerProfile.objects.create(
            user=self.farmer1, village="V1", district="Thanjavur", state="Tamil Nadu"
        )
        fp2 = FarmerProfile.objects.create(
            user=self.farmer2, village="V2", district="Madurai", state="Tamil Nadu"
        )
        m1 = FpoMembership.objects.create(farmer=fp1, fpo=self.fpo1)
        m2 = FpoMembership.objects.create(farmer=fp2, fpo=self.fpo2)

        # FPO Manager 1 lists farmers -> sees only farmer1
        self.client.force_authenticate(user=self.fpo_mgr1)
        list_res = self.client.get(reverse("farmer-profile-list"))
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        returned_ids = [item["id"] for item in list_res.data["results"]]
        self.assertIn(fp1.id, returned_ids)
        self.assertNotIn(fp2.id, returned_ids)

        # FPO Manager 1 verifies membership m1 -> 200
        verify_res = self.client.post(
            reverse("fpo-membership-verify", args=[m1.pk]),
            {"status": "VERIFIED"},
        )
        self.assertEqual(verify_res.status_code, status.HTTP_200_OK)
        fp1.refresh_from_db()
        self.assertEqual(fp1.verification_status, VerificationStatus.VERIFIED)

        # FPO Manager 1 tries to verify m2 (belongs to FPO 2) -> 404 (filtered queryset)
        verify_other = self.client.post(
            reverse("fpo-membership-verify", args=[m2.pk]),
            {"status": "VERIFIED"},
        )
        self.assertEqual(verify_other.status_code, status.HTTP_404_NOT_FOUND)
