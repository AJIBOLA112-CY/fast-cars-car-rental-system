"""
bookings.views
--------------
Customer booking API.

SECURITY / BUSINESS RULES enforced here (never trust the browser):
  * the user must be logged in;
  * the vehicle is looked up in the database and must be available;
  * prices are calculated on the server from Vehicle.price_per_day - any
    price sent by the browser is ignored;
  * pickup date cannot be in the past and return must be after pickup;
  * rental length is capped (settings.BOOKING_MAX_RENTAL_DAYS);
  * a vehicle cannot be booked for dates that overlap an existing pending or
    confirmed booking (no double booking).
"""
import json
import uuid
from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_GET, require_POST, require_http_methods

from vehicles.models import Vehicle

from .models import Booking

CENT = Decimal("0.01")


def _error(message, status=400):
    return JsonResponse({"error": message}, status=status)


def _text(data, key, max_length):
    """Return a stripped string field, or None if missing/invalid/too long."""
    value = data.get(key)
    if not isinstance(value, str):
        return None
    value = value.strip()
    if not value or len(value) > max_length:
        return None
    return value


def _find_vehicle(data):
    """Find the requested vehicle by id (preferred) or by exact name."""
    vehicle_id = data.get("vehicle_id")
    if vehicle_id not in (None, ""):
        try:
            return Vehicle.objects.filter(pk=int(vehicle_id)).first()
        except (TypeError, ValueError):
            return None
    name = _text(data, "vehicle", 150)
    if name is None:
        return None
    # Prefer an available car if several share the same name.
    return (
        Vehicle.objects.filter(name__iexact=name).order_by("-available", "id").first()
    )


@require_POST
@csrf_protect
def create_booking(request):
    """Create a pending booking for the logged-in customer."""
    if not request.user.is_authenticated:
        return _error("Please log in before making a booking.", 401)

    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return _error("Invalid booking data.")
    if not isinstance(data, dict):
        return _error("Invalid booking data.")

    # --- 1. Validate the text fields ---------------------------------------
    customer_name = _text(data, "customer_name", 150)
    customer_phone = _text(data, "customer_phone", 30)
    pickup_location = _text(data, "pickup_location", 255)
    return_location = _text(data, "return_location", 255)
    if not all([customer_name, customer_phone, pickup_location, return_location]):
        return _error("Please provide all required booking details.")

    # --- 2. Validate the dates ---------------------------------------------
    try:
        pickup_date = date.fromisoformat(str(data.get("pickup_date", "")))
        return_date = date.fromisoformat(str(data.get("return_date", "")))
    except ValueError:
        return _error("Invalid booking data. Please check the dates.")

    if pickup_date < date.today():
        return _error("Pickup date cannot be in the past.")
    if return_date <= pickup_date:
        return _error("Return date must be after pickup date.")

    rental_days = (return_date - pickup_date).days
    if rental_days > settings.BOOKING_MAX_RENTAL_DAYS:
        return _error(
            f"Rentals longer than {settings.BOOKING_MAX_RENTAL_DAYS} days "
            "must be arranged with our team via the Contact page."
        )

    # --- 3. Find the vehicle and take the price from the database ----------
    vehicle = _find_vehicle(data)
    if vehicle is None:
        return _error("The selected vehicle could not be found.", 404)
    if not vehicle.available:
        return _error("Sorry, this vehicle is not available for booking right now.", 409)

    daily_price = vehicle.price_per_day
    subtotal = (daily_price * rental_days).quantize(CENT, ROUND_HALF_UP)
    service_fee = (subtotal * Decimal(settings.BOOKING_SERVICE_FEE_RATE)).quantize(
        CENT, ROUND_HALF_UP
    )
    total_price = subtotal + service_fee

    # --- 4. Reject overlapping bookings, then save (atomic) ----------------
    with transaction.atomic():
        clash = Booking.objects.filter(
            vehicle=vehicle.name,
            status__in=["pending", "confirmed"],
            pickup_date__lt=return_date,
            return_date__gt=pickup_date,
        ).exists()
        if clash:
            return _error(
                "This vehicle is already booked for some of those dates. "
                "Please choose different dates.",
                409,
            )

        booking = Booking.objects.create(
            customer=request.user,
            vehicle=vehicle.name,
            vehicle_price=daily_price,
            customer_name=customer_name,
            customer_email=request.user.email,  # always from the account
            customer_phone=customer_phone,
            pickup_location=pickup_location,
            return_location=return_location,
            pickup_date=pickup_date,
            return_date=return_date,
            rental_days=rental_days,
            subtotal=subtotal,
            service_fee=service_fee,
            total_price=total_price,
            booking_reference="FC-" + uuid.uuid4().hex[:10].upper(),
            status="pending",
        )

    return JsonResponse(
        {
            "message": "Booking saved successfully.",
            "booking": {
                "reference": booking.booking_reference,
                "vehicle": booking.vehicle,
                "status": booking.status,
                "rental_days": booking.rental_days,
                "vehicle_price": str(booking.vehicle_price),
                "subtotal": str(booking.subtotal),
                "service_fee": str(booking.service_fee),
                "total_price": str(booking.total_price),
                "customer_name": booking.customer_name,
                "customer_email": booking.customer_email,
                "customer_phone": booking.customer_phone,
            },
        },
        status=201,
    )


@require_GET
def my_bookings(request):
    """Booking history of the logged-in customer, newest first."""
    if not request.user.is_authenticated:
        return _error("Please log in to view your bookings.", 401)

    bookings = Booking.objects.filter(customer=request.user).order_by("-created_at")

    results = [
        {
            "id": b.id,
            "reference": b.booking_reference,
            "vehicle": b.vehicle,
            "pickup_location": b.pickup_location,
            "return_location": b.return_location,
            "pickup_date": b.pickup_date.isoformat(),
            "return_date": b.return_date.isoformat(),
            "rental_days": b.rental_days,
            "subtotal": str(b.subtotal),
            "service_fee": str(b.service_fee),
            "total_price": str(b.total_price),
            "status": b.status,
            "created_at": b.created_at.isoformat(),
        }
        for b in bookings
    ]
    return JsonResponse({"bookings": results})


@require_POST
@csrf_protect
def delete_booking(request, booking_id):
    """Delete a booking owned by the logged-in customer."""
    if not request.user.is_authenticated:
        return _error("Please log in to delete a booking.", 401)

    try:
        booking = Booking.objects.get(pk=booking_id, customer=request.user)
    except Booking.DoesNotExist:
        return _error("Booking not found.", 404)

    booking.delete()
    return JsonResponse({"message": "Booking deleted successfully."})
