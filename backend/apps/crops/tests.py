from datetime import date, timedelta
from decimal import Decimal
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from apps.crops.models import (
    Crop,
    CropCategory,
    CropListing,
    ListingStatus,
    MeasurementUnit,
    PriceReference,
    QualityGrade,
)
from apps.farmers.models import FarmerProfile
from apps.users.models import UserRole

User = get_user_model()


class CropMarketplaceTests(APITestCase):
    def setUp(self):
        self.farmer_user = User.objects.create_user(
            username="crop_farmer", password="StrongPassword123!", role=UserRole.FARMER
        )
        self.farmer = FarmerProfile.objects.create(
            user=self.farmer_user,
            village="Orathanadu",
            district="Thanjavur",
            state="Tamil Nadu",
            location_consent=True,
            latitude=Decimal("10.623000"),
            longitude=Decimal("79.261000"),
        )
        self.buyer_user = User.objects.create_user(
            username="crop_buyer", password="StrongPassword123!", role=UserRole.BUYER
        )
        self.cat = CropCategory.objects.create(name="Vegetables", slug="vegetables")
        self.tomato = Crop.objects.create(
            category=self.cat, name="Tomato", default_unit=MeasurementUnit.KG
        )
        self.onion = Crop.objects.create(
            category=self.cat, name="Onion", default_unit=MeasurementUnit.KG
        )
        PriceReference.objects.create(
            crop=self.tomato,
            market_name="Koyambedu Demo",
            district="Chennai",
            state="Tamil Nadu",
            unit=MeasurementUnit.KG,
            min_price=Decimal("18.00"),
            max_price=Decimal("26.00"),
            modal_price=Decimal("22.00"),
            recorded_at=timezone.now(),
            is_simulated=True,
        )

    def test_farmer_creates_and_submits_listing(self):
        self.client.force_authenticate(user=self.farmer_user)
        today = date.today()
        res = self.client.post(
            reverse("crop-listing-list"),
            {
                "crop": self.tomato.pk,
                "variety": "Nattu",
                "quantity_total": "250.00",
                "unit": MeasurementUnit.KG,
                "expected_price_per_unit": "21.00",
                "harvest_date": str(today - timedelta(days=1)),
                "available_from": str(today),
                "district": "Thanjavur",
                "state": "Tamil Nadu",
                "quality_grade": QualityGrade.A,
            },
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["status"], ListingStatus.DRAFT)
        self.assertEqual(res.data["quantity_available"], "250.00")

        submit_res = self.client.post(
            reverse("crop-listing-submit-for-verification", args=[res.data["id"]])
        )
        self.assertEqual(submit_res.status_code, status.HTTP_200_OK)
        self.assertEqual(submit_res.data["status"], ListingStatus.PENDING_VERIFICATION)

    def test_buyer_discovery_filters_and_hides_drafts(self):
        today = date.today()
        CropListing.objects.create(
            farmer=self.farmer,
            crop=self.tomato,
            variety="Nattu",
            quantity_total=Decimal("100.00"),
            quantity_available=Decimal("100.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("20.00"),
            harvest_date=today,
            available_from=today,
            district="Thanjavur",
            state="Tamil Nadu",
            latitude=Decimal("10.623000"),
            longitude=Decimal("79.261000"),
            quality_grade=QualityGrade.A,
            status=ListingStatus.ACTIVE,
        )
        CropListing.objects.create(
            farmer=self.farmer,
            crop=self.onion,
            variety="Hidden Draft",
            quantity_total=Decimal("100.00"),
            quantity_available=Decimal("100.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("30.00"),
            harvest_date=today,
            available_from=today,
            district="Thanjavur",
            state="Tamil Nadu",
            status=ListingStatus.DRAFT,
        )

        self.client.force_authenticate(user=self.buyer_user)
        res = self.client.get(
            reverse("crop-listing-list"),
            {"search": "Tomato", "lat": "13.0827", "lon": "80.2707"},
        )
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["count"], 1)
        item = res.data["results"][0]
        self.assertEqual(item["crop_name"], "Tomato")
        self.assertIsNotNone(item["distance_km"])
        self.assertIsNotNone(item["reference_price"])
        self.assertTrue(item["reference_price"]["is_simulated"])

    def test_image_upload_validates_format(self):
        today = date.today()
        listing = CropListing.objects.create(
            farmer=self.farmer,
            crop=self.tomato,
            quantity_total=Decimal("50.00"),
            quantity_available=Decimal("50.00"),
            unit=MeasurementUnit.KG,
            expected_price_per_unit=Decimal("20.00"),
            harvest_date=today,
            available_from=today,
            district="Thanjavur",
            state="Tamil Nadu",
            status=ListingStatus.DRAFT,
        )
        self.client.force_authenticate(user=self.farmer_user)

        bad_file = SimpleUploadedFile("bad.txt", b"not an image", content_type="text/plain")
        bad_res = self.client.post(
            reverse("crop-listing-upload-image", args=[listing.pk]),
            {"image": bad_file},
            format="multipart",
        )
        self.assertEqual(bad_res.status_code, status.HTTP_400_BAD_REQUEST)

        buf = BytesIO()
        Image.new("RGB", (64, 64), color=(34, 139, 34)).save(buf, format="PNG")
        buf.seek(0)
        good_file = SimpleUploadedFile("crop.png", buf.read(), content_type="image/png")
        good_res = self.client.post(
            reverse("crop-listing-upload-image", args=[listing.pk]),
            {"image": good_file, "caption": "Fresh harvest"},
            format="multipart",
        )
        self.assertEqual(good_res.status_code, status.HTTP_201_CREATED)
