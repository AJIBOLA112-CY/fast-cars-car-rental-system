"""accounts.admin - admin screens for queries, testimonials, subscribers and site content."""
from django.contrib import admin, messages

from .models import ContactInfo, ContactMessage, SitePage, Subscriber, Testimonial


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    """Manage contact-us queries (spec: Manage Contact us Query)."""

    list_display = ("subject", "name", "email", "created_at", "is_read")
    search_fields = ("subject", "name", "email", "message")
    list_filter = ("is_read", "created_at")
    list_editable = ("is_read",)
    readonly_fields = ("created_at",)
    actions = ["mark_read", "mark_unread"]

    @admin.action(description="Mark selected queries as read")
    def mark_read(self, request, queryset):
        queryset.update(is_read=True)

    @admin.action(description="Mark selected queries as unread")
    def mark_unread(self, request, queryset):
        queryset.update(is_read=False)


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    """Activate / deactivate testimonials (spec: Manage Testimonials)."""

    list_display = ("customer", "short_message", "created_at", "is_active")
    list_filter = ("is_active", "created_at")
    search_fields = ("customer__username", "customer__email", "message")
    list_editable = ("is_active",)
    readonly_fields = ("created_at",)
    actions = ["activate", "deactivate"]

    @admin.display(description="Message")
    def short_message(self, obj):
        return obj.message[:70] + ("…" if len(obj.message) > 70 else "")

    @admin.action(description="Activate selected testimonials")
    def activate(self, request, queryset):
        queryset.update(is_active=True)

    @admin.action(description="Deactivate selected testimonials")
    def deactivate(self, request, queryset):
        queryset.update(is_active=False)


@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    """Manage newsletter subscribers."""

    list_display = ("email", "subscribed_at", "is_active")
    list_filter = ("is_active", "subscribed_at")
    search_fields = ("email",)
    list_editable = ("is_active",)
    readonly_fields = ("subscribed_at",)


@admin.register(SitePage)
class SitePageAdmin(admin.ModelAdmin):
    """Edit website page content (spec: admin can update the page content)."""

    list_display = ("key", "title", "updated_at")
    search_fields = ("key", "title", "content")
    readonly_fields = ("updated_at",)


@admin.register(ContactInfo)
class ContactInfoAdmin(admin.ModelAdmin):
    """Edit the contact details (spec: admin can update the contact us details)."""

    list_display = ("address", "phone", "email", "opening_hours", "updated_at")
    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        # Only one set of contact details should exist.
        return not ContactInfo.objects.exists()
