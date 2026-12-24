"""
accounts.views
--------------
JSON API for customer accounts and public site content.

Every endpoint returns JsonResponse. State-changing endpoints are POST-only
and protected by Django's CSRF middleware (the frontend first calls
/api/accounts/csrf/ and sends the token in the X-CSRFToken header).

Note on data layout: Django's built-in User model is used. The customer's
full name is stored in ``first_name`` and their phone number in ``last_name``.
"""
import json
import logging
import random
import string
from urllib.parse import urlencode

from django.conf import settings
from django.contrib.auth import (
    authenticate,
    login,
    logout,
    update_session_auth_hash,
)
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.core.validators import validate_email
from django.http import JsonResponse
from django.middleware.csrf import get_token
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.views.decorators.csrf import ensure_csrf_cookie
from django.views.decorators.http import require_GET, require_POST

from .models import ContactInfo, ContactMessage, SitePage, Subscriber, Testimonial

logger = logging.getLogger(__name__)

# Login throttling: after this many failed attempts the account/IP pair is
# locked for LOGIN_LOCK_SECONDS. Slows down password guessing.
MAX_LOGIN_FAILURES = 5
LOGIN_LOCK_SECONDS = 15 * 60


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def parse_request_data(request):
    """Read the JSON body and return a dict, or None if it is not valid JSON."""
    try:
        data = json.loads(request.body)
        return data if isinstance(data, dict) else None
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None


def clean(data, key, default=""):
    """Return data[key] as a stripped string (non-strings become '')."""
    value = data.get(key, default)
    return value.strip() if isinstance(value, str) else ""


def user_payload(user):
    """Public shape of a user returned by the API."""
    return {
        "full_name": user.first_name,
        "email": user.email,
        "phone": user.last_name,
    }


def error(message, status=400):
    """Shortcut for a JSON error response."""
    return JsonResponse({"error": message}, status=status)


def password_problem(password, user=None):
    """Run Django's password validators; return an error string or None."""
    try:
        validate_password(password, user=user)
    except ValidationError as exc:
        return " ".join(exc.messages)
    return None


def client_ip(request):
    """Best-effort client IP used as part of the login throttle key."""
    return request.META.get("REMOTE_ADDR", "unknown")


# ---------------------------------------------------------------------------
# Registration / login / logout
# ---------------------------------------------------------------------------

@require_POST
def register(request):
    """Create a customer account (spec: anyone can register)."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    full_name = clean(data, "full_name")
    email = clean(data, "email").lower()
    phone = clean(data, "phone")
    password = data.get("password", "")
    if not isinstance(password, str):
        password = ""

    if not all([full_name, email, phone, password]):
        return error("Please complete all required fields.")

    if len(full_name) > 150 or len(phone) > 30:
        return error("Your name or phone number is too long.")

    try:
        validate_email(email)
    except ValidationError:
        return error("Please enter a valid email address.")

    if User.objects.filter(username=email).exists() or User.objects.filter(
        email__iexact=email
    ).exists():
        return error("An account with this email already exists. Please log in.")

    # Validate against an unsaved user so the "too similar to your email/name"
    # check works.
    problem = password_problem(
        password, User(username=email, email=email, first_name=full_name)
    )
    if problem:
        return error(problem)

    user = User.objects.create_user(
        username=email, email=email, password=password, first_name=full_name
    )
    user.last_name = phone
    user.save(update_fields=["last_name"])

    return JsonResponse(
        {"message": "Account created successfully.", "user": user_payload(user)},
        status=201,
    )


@require_POST
def user_login(request):
    """Log in with email + password (spec: valid email and password)."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    email = clean(data, "email").lower()
    password = data.get("password", "")
    if not isinstance(password, str):
        password = ""

    # Throttle repeated failures for the same email from the same IP.
    throttle_key = f"login-fail:{email}:{client_ip(request)}"
    if cache.get(throttle_key, 0) >= MAX_LOGIN_FAILURES:
        return error(
            "Too many failed login attempts. Please wait 15 minutes or reset your password.",
            status=429,
        )

    account = User.objects.filter(email__iexact=email).first()
    user = authenticate(
        request,
        username=account.username if account else email,
        password=password,
    )

    if user is None:
        # Count the failure (add() keeps the original expiry on later hits).
        cache.add(throttle_key, 0, LOGIN_LOCK_SECONDS)
        try:
            cache.incr(throttle_key)
        except ValueError:
            cache.set(throttle_key, 1, LOGIN_LOCK_SECONDS)
        return error("Invalid email or password.", status=401)

    cache.delete(throttle_key)
    login(request, user)
    payload = user_payload(user)
    # The frontend may use this to show an "Admin" shortcut.
    payload["is_staff"] = user.is_staff
    return JsonResponse({"message": "Login successful.", "user": payload})


@require_POST
def user_logout(request):
    """End the session (spec: Logout)."""
    logout(request)
    return JsonResponse({"message": "Logged out successfully."})


def current_user(request):
    """Return the logged-in customer, or 401."""
    if not request.user.is_authenticated:
        return error("You are not logged in.", status=401)
    return JsonResponse(user_payload(request.user))


@ensure_csrf_cookie
def csrf_token(request):
    """Set the CSRF cookie and return the token for the frontend."""
    return JsonResponse({"csrfToken": get_token(request)})


# ---------------------------------------------------------------------------
# Profile and password (spec: update profile, update password)
# ---------------------------------------------------------------------------

@require_POST
def update_profile(request):
    """Update the logged-in customer's name and phone number."""
    if not request.user.is_authenticated:
        return error("Please log in to update your profile.", status=401)

    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    full_name = clean(data, "full_name")
    phone = clean(data, "phone")

    if not full_name or not phone:
        return error("Please enter your full name and phone number.")
    if len(full_name) > 150 or len(phone) > 30:
        return error("Your name or phone number is too long.")

    user = request.user
    user.first_name = full_name
    user.last_name = phone
    user.save(update_fields=["first_name", "last_name"])

    return JsonResponse(
        {"message": "Profile updated successfully.", "user": user_payload(user)}
    )


@require_POST
def change_password(request):
    """Change the password of the logged-in customer (needs the current one)."""
    if not request.user.is_authenticated:
        return error("Please log in to change your password.", status=401)

    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    current = data.get("current_password", "")
    new = data.get("new_password", "")
    if not isinstance(current, str) or not isinstance(new, str) or not current or not new:
        return error("Please enter your current and new password.")

    if not request.user.check_password(current):
        return error("Your current password is incorrect.")

    if current == new:
        return error("Your new password must be different from the current one.")

    problem = password_problem(new, request.user)
    if problem:
        return error(problem)

    request.user.set_password(new)
    request.user.save(update_fields=["password"])
    # Keep this browser logged in after the password hash changes.
    update_session_auth_hash(request, request.user)

    return JsonResponse({"message": "Password changed successfully."})


# ---------------------------------------------------------------------------
# OTP-verified password change (spec: send OTP when logged-in user changes
# password).  Two-step flow:
#   1. POST /api/accounts/password/change/request-otp/  (current_password)
#      → validates the current password, generates a 6-digit OTP, emails it.
#   2. POST /api/accounts/password/change/confirm/      (otp, new_password)
#      → verifies the OTP and applies the new password.
# ---------------------------------------------------------------------------


def _generate_otp():
    """Return a zero-padded numeric OTP of settings.OTP_LENGTH digits."""
    return "".join(
        random.choice(string.digits) for _ in range(settings.OTP_LENGTH)
    )


@require_POST
def password_change_request_otp(request):
    """Validate the current password and email a one-time OTP to the user."""
    if not request.user.is_authenticated:
        return error("Please log in to change your password.", status=401)

    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    current = data.get("current_password", "")
    if not isinstance(current, str) or not current:
        return error("Please enter your current password.")

    if not request.user.check_password(current):
        return error("Your current password is incorrect.")

    # Rate-limit OTP requests so the inbox is not flooded.
    user = request.user
    resend_key = f"pwd-otp-resend:{user.pk}"
    if cache.get(resend_key):
        return error(
            "An OTP was sent recently. Please wait a minute before requesting "
            "another one.",
            status=429,
        )

    otp = _generate_otp()
    cache.set(f"pwd-otp:{user.pk}", otp, settings.OTP_TTL_SECONDS)
    # Block resends for the configured cooldown.
    cache.set(resend_key, True, settings.OTP_RESEND_SECONDS)

    try:
        send_mail(
            subject="Your FAST CARS password change code",
            message=(
                f"Hello {user.first_name or 'customer'},\n\n"
                f"Use this code to change your FAST CARS password: {otp}\n\n"
                f"The code expires in "
                f"{settings.OTP_TTL_SECONDS // 60} minutes. "
                "If you did not request this change, you can ignore this email "
                "and your password will stay the same."
            ),
            from_email=None,
            recipient_list=[user.email],
            fail_silently=False,
        )
    except Exception:
        logger.exception("Could not send password-change OTP email")
        return error(
            "Could not send the OTP email. Please try again or contact support.",
            status=500,
        )

    # Mask the email address for the response, e.g. j***@gmail.com.
    email = user.email
    at = email.find("@")
    masked = email if at <= 1 else email[0] + "***" + email[at:]

    return JsonResponse(
        {"message": f"A verification code has been sent to {masked}."}
    )


@require_POST
def password_change_confirm_otp(request):
    """Verify the OTP and set the new password."""
    if not request.user.is_authenticated:
        return error("Please log in to change your password.", status=401)

    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    otp = data.get("otp", "")
    new = data.get("new_password", "")
    if not isinstance(otp, str) or not isinstance(new, str) or not otp or not new:
        return error("Please enter the OTP and your new password.")

    user = request.user
    stored_otp = cache.get(f"pwd-otp:{user.pk}")

    if stored_otp is None:
        return error(
            "Your OTP has expired. Please request a new one.",
            status=400,
        )

    if otp.strip() != stored_otp:
        return error("The OTP you entered is incorrect.", status=400)

    problem = password_problem(new, user)
    if problem:
        return error(problem)

    user.set_password(new)
    user.save(update_fields=["password"])
    # Single-use: remove the OTP and clear the resend lock.
    cache.delete(f"pwd-otp:{user.pk}")
    cache.delete(f"pwd-otp-resend:{user.pk}")
    # Keep this browser logged in after the password hash changes.
    update_session_auth_hash(request, user)

    return JsonResponse({"message": "Password changed successfully."})


# ---------------------------------------------------------------------------
# Password recovery by email link (spec: recover own password)
# ---------------------------------------------------------------------------

@require_POST
def request_password_reset(request):
    """Email a one-time reset link. Never reveals whether the email exists."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    email = clean(data, "email").lower()
    if not email:
        return error("Please enter your account email.")

    user = User.objects.filter(email__iexact=email, is_active=True).first()

    if user:
        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

        # SECURITY: the link base comes from server settings only. Using a
        # value sent by the browser would let an attacker request a reset for
        # a victim and have the victim's token sent to the attacker's site.
        reset_url = (
            f"{settings.FRONTEND_URL}/reset-password.html?"
            f"{urlencode({'uid': uid, 'token': token})}"
        )

        try:
            send_mail(
                subject="Reset your FAST CARS password",
                message=(
                    f"Hello {user.first_name or 'customer'},\n\n"
                    "Use this link to reset your FAST CARS password:\n"
                    f"{reset_url}\n\n"
                    "If you did not request this, ignore this email."
                ),
                from_email=None,
                recipient_list=[user.email],
                fail_silently=False,
            )
        except Exception:  # mail server problems must not reveal the account
            logger.exception("Could not send password reset email")

    return JsonResponse(
        {
            "message": (
                "If an account matches that email, a password reset link "
                "has been sent."
            )
        }
    )


@require_POST
def confirm_password_reset(request):
    """Set a new password using the uid + token from the emailed link."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    uid = data.get("uid", "")
    token = data.get("token", "")
    password = data.get("password", "")
    if not isinstance(uid, str) or not isinstance(token, str) or not isinstance(password, str):
        return error("Invalid request data.")

    if not uid or not token:
        return error("The reset link is incomplete. Request a new one.")

    try:
        user = User.objects.get(pk=force_str(urlsafe_base64_decode(uid)), is_active=True)
    except (ValueError, TypeError, OverflowError, User.DoesNotExist):
        user = None

    if not user or not default_token_generator.check_token(user, token):
        return error("This reset link is invalid or has expired. Request a new one.")

    problem = password_problem(password, user)
    if problem:
        return error(problem)

    user.set_password(password)
    user.save(update_fields=["password"])  # also invalidates the used token

    return JsonResponse({"message": "Password updated successfully. Please log in."})


# ---------------------------------------------------------------------------
# Phone-verified password reset (Method 2 — no email needed)
#
# The user provides their registered email AND phone number.
# If both match the account, the server returns a one-time token directly
# in the API response so the frontend can send the user straight to the
# reset-password page without sending an email.
#
# Security properties:
#   • Returns the same error whether email, phone, or both are wrong so
#     callers cannot discover which accounts exist.
#   • After 5 failed attempts the endpoint locks for 15 minutes.
#   • The token is a standard Django password-reset token and is single-use.
# ---------------------------------------------------------------------------

MAX_PHONE_RESET_FAILURES = 5
PHONE_RESET_LOCK_SECONDS = 15 * 60


def _normalise_phone(raw: str) -> str:
    """Strip spaces and dashes, then normalise +234 8xx → 08xx."""
    p = "".join(c for c in raw if c.isdigit() or c == "+")
    if p.startswith("+234"):
        p = "0" + p[4:]
    return p


@require_POST
def request_password_reset_by_phone(request):
    """Verify email + phone match and return a one-time reset token directly."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    email = clean(data, "email").lower()
    phone_raw = clean(data, "phone")

    if not email or not phone_raw:
        return error("Please enter your email address and phone number.")

    # Rate-limit by IP so an attacker cannot brute-force phone numbers.
    ip = request.META.get("REMOTE_ADDR", "unknown")
    throttle_key = f"phone-reset-fail:{email}:{ip}"
    if cache.get(throttle_key, 0) >= MAX_PHONE_RESET_FAILURES:
        return error(
            "Too many failed attempts. Please wait 15 minutes before trying again.",
            status=429,
        )

    # Look up the account — use the same generic error whether anything
    # matched or not to prevent user enumeration.
@require_POST
def request_password_reset_by_phone(request):
    """Verify email + phone match and return a one-time reset token directly."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    email = clean(data, "email").lower()
    phone_raw = clean(data, "phone")

    if not email or not phone_raw:
        return error("Please enter your email address and phone number.")

    # Rate-limit by IP so an attacker cannot brute-force phone numbers.
    ip = request.META.get("REMOTE_ADDR", "unknown")
    throttle_key = f"phone-reset-fail:{email}:{ip}"
    if cache.get(throttle_key, 0) >= MAX_PHONE_RESET_FAILURES:
        return error(
            "Too many failed attempts. Please wait 15 minutes before trying again.",
            status=429,
        )

    # Look up the account — use the same generic error whether anything
    # matched or not to prevent user enumeration.
    _generic = "The email or phone number you entered did not match our records."

    user = User.objects.filter(email__iexact=email, is_active=True).first()
    if not user:
        # Increment counter even for non-existent accounts.
        cache.add(throttle_key, 0, PHONE_RESET_LOCK_SECONDS)
        try:
            cache.incr(throttle_key)
        except ValueError:
            cache.set(throttle_key, 1, PHONE_RESET_LOCK_SECONDS)
        return error(_generic)

    # Compare normalised phone (stored in last_name by the registration view).
    stored_phone = _normalise_phone(user.last_name or "")
    provided_phone = _normalise_phone(phone_raw)

    if not stored_phone or not provided_phone or stored_phone != provided_phone:
        cache.add(throttle_key, 0, PHONE_RESET_LOCK_SECONDS)
        try:
            cache.incr(throttle_key)
        except ValueError:
            cache.set(throttle_key, 1, PHONE_RESET_LOCK_SECONDS)
        return error(_generic)

    # Match — clear the failure counter and return the reset token.
    cache.delete(throttle_key)

    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)

    return JsonResponse({
        "message": "Phone verified. You can now reset your password.",
        "uid": uid,
        "token": token,
        "full_name": user.first_name or "",
    })


# ---------------------------------------------------------------------------
# Contact us (spec: guests can send an inquiry)
# ---------------------------------------------------------------------------

@require_POST
def contact_message(request):
    """Store a contact-form query and notify the admin by email."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    name = clean(data, "name")
    email = clean(data, "email")
    subject = clean(data, "subject") or "FAST CARS contact message"
    message = clean(data, "message")

    if not name or not email or not message:
        return error("Please complete your name, email and message.")

    try:
        validate_email(email)
    except ValidationError:
        return error("Please enter a valid email address.")

    if len(message) > 5000:
        return error("Your message is too long.")

    ContactMessage.objects.create(
        name=name[:150], email=email, subject=subject[:120], message=message
    )

    try:
        send_mail(
            subject=f"FAST CARS contact: {subject[:120]}",
            message=f"From: {name} <{email}>\n\n{message}",
            from_email=None,
            recipient_list=[settings.CONTACT_NOTIFY_EMAIL],
            fail_silently=False,
        )
    except Exception:  # the query is already saved; do not fail the customer
        logger.exception("Could not send contact notification email")

    return JsonResponse(
        {"message": "Your message has been received. Thank you for contacting FAST CARS."},
        status=201,
    )


# ---------------------------------------------------------------------------
# Testimonials (spec: post and view testimonials; admin activates them)
# ---------------------------------------------------------------------------

@require_GET
def testimonials_list(request):
    """Public list of testimonials the admin has marked active."""
    testimonials = Testimonial.objects.filter(is_active=True).select_related("customer")
    results = [
        {
            "customer": t.customer.first_name or t.customer.username,
            "message": t.message,
            "created_at": t.created_at.isoformat(),
        }
        for t in testimonials
    ]
    return JsonResponse({"testimonials": results})


@require_POST
def submit_testimonial(request):
    """Logged-in customers submit a testimonial; it starts inactive."""
    if not request.user.is_authenticated:
        return error("Please log in to submit a testimonial.", status=401)

    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    message = clean(data, "message")
    if not message:
        return error("Please enter your testimonial.")
    if len(message) > 1000:
        return error("Your testimonial must not exceed 1000 characters.")

    Testimonial.objects.create(customer=request.user, message=message, is_active=False)

    return JsonResponse(
        {"message": "Thank you! Your testimonial has been submitted and is awaiting approval."},
        status=201,
    )


# ---------------------------------------------------------------------------
# Newsletter subscribers
# ---------------------------------------------------------------------------

@require_POST
def subscribe(request):
    """Add (or re-activate) a newsletter subscriber."""
    data = parse_request_data(request)
    if data is None:
        return error("Invalid request data.")

    email = clean(data, "email").lower()
    if not email:
        return error("Please enter your email address.")

    try:
        validate_email(email)
    except ValidationError:
        return error("Please enter a valid email address.")

    subscriber, created = Subscriber.objects.get_or_create(
        email=email, defaults={"is_active": True}
    )

    if not created and subscriber.is_active:
        return JsonResponse({"message": "You're already subscribed to FAST CARS updates."})

    if not created:
        subscriber.is_active = True
        subscriber.save(update_fields=["is_active"])

    return JsonResponse(
        {"message": "Thanks for subscribing to FAST CARS!"},
        status=201 if created else 200,
    )


# ---------------------------------------------------------------------------
# Admin-editable site content (spec: update page content / contact details)
# ---------------------------------------------------------------------------

@require_GET
def site_content(request):
    """Return all editable page blocks as {key: {title, content}}."""
    pages = {
        page.key: {"title": page.title, "content": page.content}
        for page in SitePage.objects.all()
    }
    return JsonResponse({"pages": pages})


@require_GET
def contact_info(request):
    """Return the contact details shown on the Contact page (empty if unset)."""
    info = ContactInfo.objects.first()
    if info is None:
        return JsonResponse({"contact": {}})
    return JsonResponse(
        {
            "contact": {
                "address": info.address,
                "phone": info.phone,
                "email": info.email,
                "opening_hours": info.opening_hours,
            }
        }
    )
