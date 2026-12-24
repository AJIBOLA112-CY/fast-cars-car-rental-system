from django.http import JsonResponse
from django.views.decorators.http import require_GET
from .models import Vehicle


@require_GET
def vehicle_list(request):
    """Return available vehicles, optionally filtered by brand and/or search.

    Query parameters (all optional):
        brand  – exact brand name, e.g. ?brand=Toyota
        search – case-insensitive partial match on name or brand, e.g. ?search=cam
    """
    vehicles = Vehicle.objects.filter(available=True).select_related("brand")

    brand = request.GET.get("brand", "").strip()
    if brand:
        vehicles = vehicles.filter(brand__name__iexact=brand)

    search = request.GET.get("search", "").strip()
    if search:
        vehicles = vehicles.filter(name__icontains=search) | vehicles.filter(
            brand__name__icontains=search
        )

    data = [
        {
            "id": vehicle.id,
            "name": vehicle.name,
            "brand": vehicle.brand.name,
            "description": vehicle.description,
            "price_per_day": str(vehicle.price_per_day),
            "image_url": vehicle.image_url,
            "transmission": vehicle.transmission,
            "seats": vehicle.seats,
            "fuel_type": vehicle.fuel_type,
            "vehicle_type": vehicle.vehicle_type,
            "available": vehicle.available,
        }
        for vehicle in vehicles
    ]

    return JsonResponse({"vehicles": data})


@require_GET
def brand_list(request):
    """Return the distinct list of brands that have at least one available car."""
    brands = (
        Vehicle.objects.filter(available=True)
        .select_related("brand")
        .values_list("brand__name", flat=True)
        .distinct()
        .order_by("brand__name")
    )
    return JsonResponse({"brands": list(brands)})
