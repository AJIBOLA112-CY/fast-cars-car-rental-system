"""
accounts.models
---------------
Data models for everything that is not a vehicle or a booking:

* ContactMessage  - queries sent through the public "Contact us" form.
* Testimonial     - customer reviews; hidden until an admin activates them.
* Subscriber      - newsletter sign-ups.
* SitePage        - admin-editable page content (spec: "admin can update the
                    page content").
* ContactInfo     - admin-editable contact details shown on the Contact page
                    (spec: "admin can update the contact us details").
"""
from django.db import models


class ContactMessage(models.Model):
    """A query submitted by a guest or customer via the Contact page."""

    name = models.CharField(max_length=150)
    email = models.EmailField()
    subject = models.CharField(max_length=120)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    # Lets the admin track which queries have already been handled.
    is_read = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.subject} — {self.email}"

    class Meta:
        ordering = ["-created_at"]


class Testimonial(models.Model):
    """A customer testimonial. Public only when is_active is True."""

    customer = models.ForeignKey(
        "auth.User",
        on_delete=models.CASCADE,
        related_name="testimonials",
    )
    message = models.TextField(max_length=1000)
    # Admin switches this on/off ("Manage Testimonials - Active and Inactive").
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Testimonial by {self.customer}"

    class Meta:
        ordering = ["-created_at"]


class Subscriber(models.Model):
    """Email address subscribed to FAST CARS updates."""

    email = models.EmailField(unique=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-subscribed_at"]

    def __str__(self):
        return self.email


class SitePage(models.Model):
    """
    Editable block of page text.

    Each row is identified by a short ``key`` (for example ``about-intro``).
    The frontend asks the API for these keys and replaces the matching
    element's text. If a key has no row, the static text already in the HTML
    stays in place, so the site never shows an empty section.
    """

    key = models.SlugField(
        max_length=60,
        unique=True,
        help_text="Identifier used by the website, e.g. 'about-intro'. Do not change on existing rows.",
    )
    title = models.CharField(max_length=150, blank=True)
    content = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["key"]

    def __str__(self):
        return self.key


class ContactInfo(models.Model):
    """
    Contact details shown on the Contact page.

    Intended to hold exactly ONE row; the admin form blocks adding a second
    one (see accounts.admin.ContactInfoAdmin).
    """

    address = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    opening_hours = models.CharField(max_length=150, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Contact us details"
        verbose_name_plural = "Contact us details"

    def __str__(self):
        return "FAST CARS contact details"
