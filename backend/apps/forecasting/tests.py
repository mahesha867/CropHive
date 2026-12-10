from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.users.models import UserRole

User = get_user_model()


class ForecastingAPITests(APITestCase):
    def test_admin_can_refresh_forecasts_and_non_admin_blocked(self):
        buyer = User.objects.create_user(
            username="fc_buyer", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.client.force_authenticate(user=buyer)
        unauth = self.client.post(reverse("forecast-refresh-forecasts"))
        self.assertEqual(unauth.status_code, status.HTTP_403_FORBIDDEN)

        admin = User.objects.create_user(
            username="fc_admin", password="StrongPassword123!", role=UserRole.ADMIN
        )
        self.client.force_authenticate(user=admin)
        res = self.client.post(reverse("forecast-refresh-forecasts"))
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["forecasts_generated"], 15)
        self.assertTrue(res.data["model"]["is_synthetic_demo"])

        list_res = self.client.get(reverse("forecast-list"), {"crop_name": "Tomato"})
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(list_res.data["count"], 3)
