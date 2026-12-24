"""Admin dashboard with site-wide counts (spec: Admin Dashboard)."""
from django.apps import apps
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from django.shortcuts import render

from .models import ContactMessage, Subscriber, Testimonial


def admin_stats_dashboard(request):
    """Render the counts page. Only active staff users may open it."""
    if not request.user.is_active or not request.user.is_staff:
        raise PermissionDenied

    User = get_user_model()
    Booking = apps.get_model("bookings", "Booking")
    Vehicle = apps.get_model("vehicles", "Vehicle")
    Brand = apps.get_model("vehicles", "Brand")

    context = {
        **admin.site.each_context(request),
        "title": "FAST CARS Dashboard",
        # Registered customers only (staff/admin accounts are not customers).
        "total_users": User.objects.filter(is_staff=False).count(),
        "total_bookings": Booking.objects.count(),
        "pending_bookings": Booking.objects.filter(status="pending").count(),
        "confirmed_bookings": Booking.objects.filter(status="confirmed").count(),
        "cancelled_bookings": Booking.objects.filter(status="cancelled").count(),
        "total_vehicles": Vehicle.objects.count(),
        "total_brands": Brand.objects.count(),
        "total_subscribers": Subscriber.objects.count(),
        "active_subscribers": Subscriber.objects.filter(is_active=True).count(),
        "total_queries": ContactMessage.objects.count(),
        "unread_queries": ContactMessage.objects.filter(is_read=False).count(),
        "pending_testimonials": Testimonial.objects.filter(is_active=False).count(),
    }
    return render(request, "accounts/admin_dashboard.html", context)
