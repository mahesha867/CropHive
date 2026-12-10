"""Seed realistic, internally consistent Indian agricultural demo data."""
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.buyers.models import BuyerProfile, BuyerType
from apps.crops.models import (
    Crop,
    CropCategory,
    CropListing,
    ListingStatus,
    MeasurementUnit,
    PriceReference,
    QualityGrade,
)
from apps.farmers.models import FPO, FarmerProfile, FpoMembership, VerificationStatus
from apps.quality.models import QualityChecklist
from apps.services.models import StorageFacility
from apps.users.models import UserRole

User = get_user_model()


class Command(BaseCommand):
    help = "Seed reproducible CropHive demonstration data (labelled synthetic/demo)."

    def handle(self, *args, **options):
        admin_user, created = User.objects.get_or_create(
            username="admin_demo",
            defaults={
                "email": "admin@crophive.local",
                "role": UserRole.ADMIN,
                "is_staff": True,
                "is_superuser": True,
                "is_verified": True,
            },
        )
        if created:
            admin_user.set_password("CropHiveAdmin123!")
            admin_user.save()

        fpo_mgr, created = User.objects.get_or_create(
            username="kaveri_fpo",
            defaults={
                "email": "fpo@crophive.local",
                "phone": "9000011111",
                "role": UserRole.FPO_MANAGER,
                "preferred_language": "ta",
                "is_verified": True,
            },
        )
        if created:
            fpo_mgr.set_password("CropHiveDemo123!")
            fpo_mgr.save()

        fpo, _ = FPO.objects.get_or_create(
            registration_number="TN-FPO-2026-01",
            defaults={
                "name": "Kaveri Delta Farmers Producer Co.",
                "manager": fpo_mgr,
                "district": "Thanjavur",
                "state": "Tamil Nadu",
                "contact_phone": "9000011111",
                "is_verified": True,
            },
        )

        farmer_specs = [
            ("selvam_farmer", "ta", "Orathanadu", "Thanjavur", "Tamil Nadu", "10.623000", "79.261000"),
            ("patil_farmer", "hi", "Niphad", "Nashik", "Maharashtra", "20.077000", "74.108000"),
            ("singh_farmer", "hi", "Khanna", "Ludhiana", "Punjab", "30.705000", "76.221000"),
        ]
        farmers = []
        for uname, lang, village, dist, state, lat, lon in farmer_specs:
            u, c = User.objects.get_or_create(
                username=uname,
                defaults={
                    "role": UserRole.FARMER,
                    "preferred_language": lang,
                    "is_verified": True,
                },
            )
            if c:
                u.set_password("CropHiveDemo123!")
                u.save()
            fp, _ = FarmerProfile.objects.get_or_create(
                user=u,
                defaults={
                    "village": village,
                    "district": dist,
                    "state": state,
                    "farm_size_acres": Decimal("4.50"),
                    "location_consent": True,
                    "latitude": Decimal(lat),
                    "longitude": Decimal(lon),
                    "verification_status": VerificationStatus.VERIFIED,
                },
            )
            farmers.append(fp)

        FpoMembership.objects.get_or_create(
            farmer=farmers[0],
            fpo=fpo,
            defaults={"status": VerificationStatus.VERIFIED, "verified_by": fpo_mgr, "verified_at": timezone.now()},
        )

        buyer_user, c = User.objects.get_or_create(
            username="freshmart_buyer",
            defaults={
                "email": "procurement@freshmart.local",
                "phone": "9000022222",
                "role": UserRole.BUYER,
                "is_verified": True,
            },
        )
        if c:
            buyer_user.set_password("CropHiveDemo123!")
            buyer_user.save()
        BuyerProfile.objects.get_or_create(
            user=buyer_user,
            defaults={
                "buyer_type": BuyerType.RETAILER,
                "organization_name": "FreshMart Retail Chain",
                "district": "Chennai",
                "state": "Tamil Nadu",
                "delivery_address": "14 Koyambedu Wholesale Market Rd, Chennai",
            },
        )

        cat_veg, _ = CropCategory.objects.get_or_create(slug="vegetables", defaults={"name": "Vegetables"})
        cat_grain, _ = CropCategory.objects.get_or_create(slug="grains", defaults={"name": "Grains & Cereals"})

        QualityChecklist.objects.get_or_create(
            category=cat_veg,
            defaults={
                "criteria": [
                    "Freshness & Firmness",
                    "Size Uniformity",
                    "Blemish & Pest Free",
                    "Cleanliness & Sorting",
                    "Harvest Maturity",
                ]
            },
        )
        QualityChecklist.objects.get_or_create(
            category=cat_grain,
            defaults={
                "criteria": [
                    "Moisture Content (<14%)",
                    "Grain Size & Weight",
                    "Foreign Matter Free",
                    "Pest/Weevil Free",
                    "Color & Aroma",
                ]
            },
        )

        tomato, _ = Crop.objects.get_or_create(name="Tomato", defaults={"category": cat_veg, "default_unit": MeasurementUnit.KG, "has_msp": False})
        onion, _ = Crop.objects.get_or_create(name="Onion", defaults={"category": cat_veg, "default_unit": MeasurementUnit.KG, "has_msp": False})
        paddy, _ = Crop.objects.get_or_create(name="Paddy (Ponni)", defaults={"category": cat_grain, "default_unit": MeasurementUnit.QUINTAL, "has_msp": True})

        now = timezone.now()
        PriceReference.objects.get_or_create(
            crop=tomato,
            market_name="Koyambedu Mandi (Demo)",
            district="Chennai",
            state="Tamil Nadu",
            defaults={
                "unit": MeasurementUnit.KG,
                "min_price": Decimal("18.00"),
                "max_price": Decimal("28.00"),
                "modal_price": Decimal("23.00"),
                "msp_price": None,
                "recorded_at": now,
                "is_simulated": True,
            },
        )
        PriceReference.objects.get_or_create(
            crop=onion,
            market_name="Lasalgaon APMC (Demo)",
            district="Nashik",
            state="Maharashtra",
            defaults={
                "unit": MeasurementUnit.KG,
                "min_price": Decimal("22.00"),
                "max_price": Decimal("32.00"),
                "modal_price": Decimal("27.00"),
                "msp_price": None,
                "recorded_at": now,
                "is_simulated": True,
            },
        )
        PriceReference.objects.get_or_create(
            crop=paddy,
            market_name="Thanjavur Regulated Market (Demo)",
            district="Thanjavur",
            state="Tamil Nadu",
            defaults={
                "unit": MeasurementUnit.QUINTAL,
                "min_price": Decimal("2200.00"),
                "max_price": Decimal("2450.00"),
                "modal_price": Decimal("2320.00"),
                "msp_price": Decimal("2300.00"),
                "recorded_at": now,
                "is_simulated": True,
            },
        )

        today = date.today()
        listings = [
            (farmers[0], tomato, "Nattu Hybrid", Decimal("500.00"), MeasurementUnit.KG, Decimal("21.50"), QualityGrade.A, ListingStatus.ACTIVE),
            (farmers[1], onion, "Red Nashik", Decimal("1200.00"), MeasurementUnit.KG, Decimal("25.00"), QualityGrade.A, ListingStatus.ACTIVE),
            (farmers[0], paddy, "Improved White Ponni", Decimal("45.00"), MeasurementUnit.QUINTAL, Decimal("2380.00"), QualityGrade.B, ListingStatus.ACTIVE),
        ]
        for farmer, crop, variety, qty, unit, price, grade, st in listings:
            CropListing.objects.get_or_create(
                farmer=farmer,
                crop=crop,
                variety=variety,
                defaults={
                    "quantity_total": qty,
                    "quantity_available": qty,
                    "unit": unit,
                    "expected_price_per_unit": price,
                    "harvest_date": today - timedelta(days=2),
                    "available_from": today,
                    "district": farmer.district,
                    "state": farmer.state,
                    "latitude": farmer.latitude,
                    "longitude": farmer.longitude,
                    "quality_grade": grade,
                    "status": st,
                    "description": f"Fresh {variety} {crop.name} directly from {farmer.village}, {farmer.district}.",
                },
            )

        StorageFacility.objects.get_or_create(
            name="Thanjavur Agro Cold Hub (Demo Partner)",
            district="Thanjavur",
            state="Tamil Nadu",
            defaults={
                "supported_crops": "Tomato, Onion, Fruits",
                "total_capacity_kg": Decimal("50000.00"),
                "available_capacity_kg": Decimal("42000.00"),
                "temperature_range_c": "4°C to 8°C",
                "charge_per_kg_per_day": Decimal("0.35"),
                "is_demo_partner": True,
            },
        )

        self.stdout.write(self.style.SUCCESS("Seeded CropHive demo data successfully."))
