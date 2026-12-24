"""
vehicles.models
---------------
Brand and Vehicle catalogue managed by the admin.
"""
from django.db import models


class Brand(models.Model):
    """A vehicle make, e.g. Toyota or Mercedes-Benz."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Vehicle(models.Model):
    """A car that customers can rent."""

    TRANSMISSION_CHOICES = [
        ("Automatic", "Automatic"),
        ("Manual", "Manual"),
    ]

    FUEL_CHOICES = [
        ("Petrol", "Petrol"),
        ("Diesel", "Diesel"),
        ("Hybrid", "Hybrid"),
        ("Electric", "Electric"),
    ]

    TYPE_CHOICES = [
        ("Sedan", "Sedan"),
        ("SUV", "SUV"),
        ("Sports", "Sports"),
        ("Luxury", "Luxury"),
    ]

    name = models.CharField(max_length=150)

    # PROTECT: a brand that still has vehicles cannot be deleted by accident.
    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
        related_name="vehicles",
    )

    description = models.TextField(blank=True)

    # The ONLY price the booking system trusts (never a price from the browser).
    price_per_day = models.DecimalField(max_digits=12, decimal_places=2)

    # Either a full https:// URL or a path relative to the frontend folder
    # (for example "images/car1.jpg"). CharField because URLField rejects
    # relative paths.
    image_url = models.CharField(max_length=500, blank=True)

    transmission = models.CharField(
        max_length=20, choices=TRANSMISSION_CHOICES, default="Automatic"
    )
    seats = models.PositiveSmallIntegerField(default=5)
    fuel_type = models.CharField(
        max_length=20, choices=FUEL_CHOICES, default="Petrol"
    )
    vehicle_type = models.CharField(
        max_length=20, choices=TYPE_CHOICES, default="Sedan"
    )

    # Admin can switch a car off without deleting it.
    available = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name
