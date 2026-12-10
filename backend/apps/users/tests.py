from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.core.models import AuditLog
from apps.users.models import UserRole

User = get_user_model()


class AuthAndRBACTests(APITestCase):
    def test_public_registration_and_jwt_login(self):
        res = self.client.post(
            reverse("auth-register"),
            {
                "username": "ravi_farmer",
                "password": "StrongPassword123!",
                "email": "ravi@example.com",
                "phone": "9876543210",
                "role": UserRole.FARMER,
                "preferred_language": "ta",
            },
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["role"], UserRole.FARMER)

        token_res = self.client.post(
            reverse("token-obtain"),
            {"username": "ravi_farmer", "password": "StrongPassword123!"},
        )
        self.assertEqual(token_res.status_code, status.HTTP_200_OK)
        self.assertIn("access", token_res.data)

        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token_res.data['access']}")
        me_res = self.client.get(reverse("auth-me"))
        self.assertEqual(me_res.status_code, status.HTTP_200_OK)
        self.assertEqual(me_res.data["username"], "ravi_farmer")

    def test_public_registration_blocks_admin_role(self):
        res = self.client.post(
            reverse("auth-register"),
            {
                "username": "evil_admin",
                "password": "StrongPassword123!",
                "role": UserRole.ADMIN,
            },
        )
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_non_admin_cannot_access_admin_users_endpoint(self):
        farmer = User.objects.create_user(
            username="f1", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.client.force_authenticate(user=farmer)
        res = self.client.get(reverse("admin-users-list"))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_user_update_creates_audit_log(self):
        admin = User.objects.create_user(
            username="admin1", password="StrongPassword123!", role=UserRole.ADMIN
        )
        target = User.objects.create_user(
            username="target1", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.client.force_authenticate(user=admin)
        res = self.client.patch(
            reverse("admin-users-detail", args=[target.pk]),
            {"is_verified": True},
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        target.refresh_from_db()
        self.assertTrue(target.is_verified)
        self.assertTrue(
            AuditLog.objects.filter(
                action="USER_UPDATED_BY_ADMIN", target_id=str(target.pk)
            ).exists()
        )
