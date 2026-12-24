"""bookings.admin - admin can confirm and cancel bookings (spec: Manage Booking)."""
from django.contrib import admin, messages

from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "booking_reference", "vehicle", "customer_name", "customer_email",
        "pickup_date", "return_date", "total_price", "status", "created_at",
    )
    list_filter = ("status", "pickup_date", "created_at")
    search_fields = ("booking_reference", "vehicle", "customer_name", "customer_email")
    readonly_fields = ("booking_reference", "created_at")
    date_hierarchy = "created_at"
    actions = ["confirm_bookings", "cancel_bookings", "complete_bookings"]

    @admin.action(description="Confirm selected bookings")
    def confirm_bookings(self, request, queryset):
        # Only pending bookings can be confirmed.
        updated = queryset.filter(status="pending").update(status="confirmed")
        self.message_user(request, f"{updated} booking(s) confirmed.", messages.SUCCESS)

    @admin.action(description="Cancel selected bookings")
    def cancel_bookings(self, request, queryset):
        # Completed bookings are history and cannot be cancelled.
        updated = queryset.exclude(status__in=["completed", "cancelled"]).update(
            status="cancelled"
        )
        self.message_user(request, f"{updated} booking(s) cancelled.", messages.SUCCESS)

    @admin.action(description="Mark selected confirmed bookings as completed")
    def complete_bookings(self, request, queryset):
        updated = queryset.filter(status="confirmed").update(status="completed")
        self.message_user(request, f"{updated} booking(s) marked completed.", messages.SUCCESS)
