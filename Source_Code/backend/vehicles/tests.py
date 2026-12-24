"""Tests for the vehicle catalogue API and the seed command."""
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from vehicles.models import Brand, Vehicle


class VehicleApiTests(TestCase):
    def setUp(self):
        self.brand = Brand.objects.create(name="Toyota")
        self.brand2 = Brand.objects.create(name="BMW")

    def test_only_available_vehicles_listed(self):
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=70000)
        Vehicle.objects.create(name="Hidden", brand=self.brand, price_per_day=1, available=False)
        data = self.client.get(reverse("vehicle-list")).json()["vehicles"]
        self.assertEqual([v["name"] for v in data], ["Camry"])
        self.assertEqual(data[0]["price_per_day"], "70000.00")

    def test_list_is_get_only(self):
        self.assertEqual(self.client.post(reverse("vehicle-list")).status_code, 405)

    def test_brand_with_vehicles_cannot_be_deleted(self):
        from django.db.models import ProtectedError
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=1)
        with self.assertRaises(ProtectedError):
            self.brand.delete()

    def test_filter_by_brand(self):
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=70000)
        Vehicle.objects.create(name="Prado", brand=self.brand, price_per_day=120000)
        Vehicle.objects.create(name="M4", brand=self.brand2, price_per_day=140000)
        data = self.client.get(reverse("vehicle-list"), {"brand": "Toyota"}).json()["vehicles"]
        self.assertEqual(sorted(v["name"] for v in data), ["Camry", "Prado"])

    def test_filter_by_brand_case_insensitive(self):
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=70000)
        data = self.client.get(reverse("vehicle-list"), {"brand": "toyota"}).json()["vehicles"]
        self.assertEqual(len(data), 1)

    def test_search_by_name(self):
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=70000)
        Vehicle.objects.create(name="Prado", brand=self.brand, price_per_day=120000)
        data = self.client.get(reverse("vehicle-list"), {"search": "cam"}).json()["vehicles"]
        self.assertEqual([v["name"] for v in data], ["Camry"])

    def test_search_by_brand(self):
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=70000)
        Vehicle.objects.create(name="M4", brand=self.brand2, price_per_day=140000)
        data = self.client.get(reverse("vehicle-list"), {"search": "bmw"}).json()["vehicles"]
        self.assertEqual([v["name"] for v in data], ["M4"])

    def test_brand_and_search_combined(self):
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=70000)
        Vehicle.objects.create(name="Prado", brand=self.brand, price_per_day=120000)
        Vehicle.objects.create(name="M4", brand=self.brand2, price_per_day=140000)
        data = self.client.get(
            reverse("vehicle-list"), {"brand": "Toyota", "search": "cam"}
        ).json()["vehicles"]
        self.assertEqual([v["name"] for v in data], ["Camry"])

    def test_brands_endpoint_returns_distinct(self):
        Vehicle.objects.create(name="Camry", brand=self.brand, price_per_day=70000)
        Vehicle.objects.create(name="Prado", brand=self.brand, price_per_day=120000)
        Vehicle.objects.create(name="M4", brand=self.brand2, price_per_day=140000)
        Vehicle.objects.create(name="Hidden", brand=self.brand, price_per_day=1, available=False)
        brands = self.client.get(reverse("brand-list")).json()["brands"]
        self.assertEqual(brands, ["BMW", "Toyota"])


class SeedCommandTests(TestCase):
    def test_seed_is_idempotent_and_keeps_admin_edits(self):
        brand = Brand.objects.create(name="Toyota")
        Vehicle.objects.create(name="Toyota Camry", brand=brand, price_per_day=99999)
        call_command("seed_demo_data", verbosity=0)
        call_command("seed_demo_data", verbosity=0)
        self.assertEqual(Vehicle.objects.count(), 13)
        self.assertEqual(Vehicle.objects.get(name="Toyota Camry").price_per_day, 99999)  # not overwritten
