"""vehicles.admin - admin screens for brands and vehicles (spec: create/manage brands, post/manage vehicles)."""
from django.contrib import admin

from .models import Brand, Vehicle


@admin.register(Brand)
class BrandAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "description")
    search_fields = ("name",)


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = (
        "id", "name", "brand", "vehicle_type", "price_per_day", "available",
    )
    list_filter = ("brand", "vehicle_type", "fuel_type", "transmission", "available")
    search_fields = ("name", "brand__name")
    list_editable = ("price_per_day", "available")
