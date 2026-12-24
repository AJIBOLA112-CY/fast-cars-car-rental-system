
from django.db import models
from django.contrib.auth.models import User


class Booking(models.Model):

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("confirmed", "Confirmed"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    # Customer who made the booking
    customer = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="bookings",
    )

    # Vehicle details
    vehicle = models.CharField(max_length=150)
    vehicle_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
    )

    # Customer contact details for this booking
    customer_name = models.CharField(max_length=150)
    customer_email = models.EmailField()
    customer_phone = models.CharField(max_length=30)

    # Rental details
    pickup_location = models.CharField(max_length=255)
    return_location = models.CharField(max_length=255)
    pickup_date = models.DateField()
    return_date = models.DateField()
    rental_days = models.PositiveIntegerField()

    # Price breakdown
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    service_fee = models.DecimalField(max_digits=12, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)

    # Booking tracking
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
    )
    booking_reference = models.CharField(
        max_length=30,
        unique=True,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.booking_reference} - {self.customer_email}"
