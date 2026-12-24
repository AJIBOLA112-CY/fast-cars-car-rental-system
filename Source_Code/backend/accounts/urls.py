"""accounts.urls - routes mounted under /api/accounts/."""
from django.urls import path

from . import views

urlpatterns = [
    # Authentication
    path("register/", views.register, name="register"),
    path("login/", views.user_login, name="login"),
    path("logout/", views.user_logout, name="logout"),
    path("me/", views.current_user, name="current_user"),
    path("csrf/", views.csrf_token, name="csrf_token"),
    # Profile
    path("profile/", views.update_profile, name="update_profile"),
    path("password/change/", views.change_password, name="change_password"),
    # OTP-verified password change (logged-in users)
    path("password/change/request-otp/", views.password_change_request_otp, name="password_change_request_otp"),
    path("password/change/confirm/", views.password_change_confirm_otp, name="password_change_confirm_otp"),
    # Password recovery
    path("password-reset/request/", views.request_password_reset, name="password_reset_request"),
    path("password-reset/request-by-phone/", views.request_password_reset_by_phone, name="password_reset_request_by_phone"),
    path("password-reset/confirm/", views.confirm_password_reset, name="password_reset_confirm"),
    # Public features
    path("contact/", views.contact_message, name="contact_message"),
    path("testimonials/", views.testimonials_list, name="testimonials_list"),
    path("testimonials/submit/", views.submit_testimonial, name="submit_testimonial"),
    path("subscribe/", views.subscribe, name="subscribe"),
    # Admin-editable content
    path("site-content/", views.site_content, name="site_content"),
    path("contact-info/", views.contact_info, name="contact_info"),
]
