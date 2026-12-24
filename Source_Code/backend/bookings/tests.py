"""Tests for the booking API and the admin confirm / cancel actions."""
import json
from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from bookings.models import Booking
from vehicles.models import Brand, Vehicle

PW = "Sturdy#Pass2026"


def day(offset):
    return (date.today() + timedelta(days=offset)).isoformat()


class BookingApiTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("ada@example.com", "ada@example.com", PW, first_name="Ada")
        self.other = User.objects.create_user("bob@example.com", "bob@example.com", PW)
        brand = Brand.objects.create(name="Toyota")
        self.car = Vehicle.objects.create(name="Toyota Camry", brand=brand, price_per_day=Decimal("70000"))
        self.client.login(username="ada@example.com", password=PW)

    def payload(self, **kw):
        base = {
            "vehicle": "Toyota Camry", "customer_name": "Ada Obi", "customer_phone": "0800",
            "pickup_location": "Ikeja", "return_location": "Lekki",
            "pickup_date": day(5), "return_date": day(8),
        }
        base.update(kw)
        return base

    def book(self, client=None, **kw):
        return (client or self.client).post(
            reverse("bookings:create_booking"), json.dumps(self.payload(**kw)),
            content_type="application/json")

    def test_requires_login(self):
        self.assertEqual(self.book(client=Client()).status_code, 401)

    def test_price_comes_from_database_not_browser(self):
        """Regression: a tampered price must be ignored."""
        r = self.book(vehicle_price=1, subtotal=1, service_fee=0, total_price=1, rental_days=1)
        self.assertEqual(r.status_code, 201)
        b = Booking.objects.get()
        self.assertEqual(b.vehicle_price, Decimal("70000"))
        self.assertEqual(b.rental_days, 3)
        self.assertEqual(b.subtotal, Decimal("210000.00"))
        self.assertEqual(b.service_fee, Decimal("10500.00"))  # 5%
        self.assertEqual(b.total_price, Decimal("220500.00"))
        self.assertEqual(b.status, "pending")
        self.assertEqual(b.customer_email, "ada@example.com")  # from the account
        self.assertTrue(b.booking_reference.startswith("FC-"))

    def test_can_book_by_vehicle_id(self):
        self.assertEqual(self.book(vehicle="", vehicle_id=self.car.id).status_code, 201)

    def test_unknown_vehicle(self):
        self.assertEqual(self.book(vehicle="Ghost Car").status_code, 404)

    def test_unavailable_vehicle(self):
        self.car.available = False
        self.car.save()
        self.assertEqual(self.book().status_code, 409)

    def test_date_rules(self):
        self.assertEqual(self.book(pickup_date=day(-1), return_date=day(2)).status_code, 400)  # past
        self.assertEqual(self.book(pickup_date=day(5), return_date=day(5)).status_code, 400)   # same day
        self.assertEqual(self.book(pickup_date=day(5), return_date=day(4)).status_code, 400)   # reversed
        self.assertEqual(self.book(pickup_date="soon").status_code, 400)                        # garbage
        self.assertEqual(self.book(pickup_date=day(1), return_date=day(200)).status_code, 400)  # too long
        self.assertEqual(Booking.objects.count(), 0)

    def test_pickup_today_is_allowed(self):
        self.assertEqual(self.book(pickup_date=day(0), return_date=day(1)).status_code, 201)

    def test_missing_or_invalid_fields(self):
        self.assertEqual(self.book(customer_phone="").status_code, 400)
        self.assertEqual(self.book(pickup_location=123).status_code, 400)
        r = self.client.post(reverse("bookings:create_booking"), "[]", content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_double_booking_blocked_for_overlap_but_not_adjacent(self):
        self.assertEqual(self.book(pickup_date=day(5), return_date=day(8)).status_code, 201)
        bob = Client(); bob.login(username="bob@example.com", password=PW)
        self.assertEqual(self.book(client=bob, pickup_date=day(7), return_date=day(10)).status_code, 409)
        self.assertEqual(self.book(client=bob, pickup_date=day(8), return_date=day(10)).status_code, 201)  # back-to-back ok

    def test_cancelled_booking_frees_the_dates(self):
        self.book(pickup_date=day(5), return_date=day(8))
        Booking.objects.update(status="cancelled")
        bob = Client(); bob.login(username="bob@example.com", password=PW)
        self.assertEqual(self.book(client=bob, pickup_date=day(5), return_date=day(8)).status_code, 201)

    def test_my_bookings_only_returns_own(self):
        self.book()
        bob = Client(); bob.login(username="bob@example.com", password=PW)
        self.assertEqual(len(bob.get(reverse("bookings:my_bookings")).json()["bookings"]), 0)
        mine = self.client.get(reverse("bookings:my_bookings")).json()["bookings"]
        self.assertEqual(len(mine), 1)
        self.assertEqual(self.client.get(reverse("bookings:my_bookings")).status_code, 200)
        self.assertEqual(Client().get(reverse("bookings:my_bookings")).status_code, 401)

    def test_csrf_is_enforced_for_browsers(self):
        strict = Client(enforce_csrf_checks=True)
        strict.login(username="ada@example.com", password=PW)
        r = strict.post(reverse("bookings:create_booking"), json.dumps(self.payload()), content_type="application/json")
        self.assertEqual(r.status_code, 403)


class BookingAdminActionTests(TestCase):
    def setUp(self):
        User.objects.create_superuser("boss", "boss@example.com", PW)
        cust = User.objects.create_user("ada@example.com", "ada@example.com", PW)
        self.ids = {}
        for status in ["pending", "confirmed", "completed", "cancelled"]:
            b = Booking.objects.create(
                customer=cust, vehicle="Car", vehicle_price=1, customer_name="A", customer_email="a@b.com",
                customer_phone="1", pickup_location="x", return_location="y", pickup_date=date.today(),
                return_date=date.today() + timedelta(days=1), rental_days=1, subtotal=1, service_fee=0,
                total_price=1, status=status, booking_reference=f"FC-{status}")
            self.ids[status] = b.pk
        self.client.login(username="boss", password=PW)

    def run_action(self, action):
        return self.client.post("/admin/bookings/booking/", {
            "action": action, "_selected_action": list(self.ids.values())})

    def status(self, key):
        return Booking.objects.get(pk=self.ids[key]).status

    def test_confirm_only_affects_pending(self):
        self.run_action("confirm_bookings")
        self.assertEqual(self.status("pending"), "confirmed")
        self.assertEqual(self.status("cancelled"), "cancelled")
        self.assertEqual(self.status("completed"), "completed")

    def test_cancel_skips_completed(self):
        self.run_action("cancel_bookings")
        self.assertEqual(self.status("pending"), "cancelled")
        self.assertEqual(self.status("confirmed"), "cancelled")
        self.assertEqual(self.status("completed"), "completed")

    def test_complete_only_affects_confirmed(self):
        self.run_action("complete_bookings")
        self.assertEqual(self.status("confirmed"), "completed")
        self.assertEqual(self.status("pending"), "pending")
