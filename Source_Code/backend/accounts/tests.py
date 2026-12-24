"""Tests for accounts: registration, login, profile, passwords, contact, testimonials, content."""
import json

from django.contrib.auth.models import User
from django.core import mail
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from accounts.models import ContactInfo, ContactMessage, SitePage, Subscriber, Testimonial

STRONG = "Sturdy#Pass2026"


def post(client, name, payload):
    """POST JSON to a named URL."""
    return client.post(reverse(name), json.dumps(payload), content_type="application/json")


def make_user(email="ada@example.com", password=STRONG, name="Ada Obi", phone="0800111222"):
    user = User.objects.create_user(username=email, email=email, password=password, first_name=name)
    user.last_name = phone
    user.save()
    return user


class RegistrationTests(TestCase):
    def setUp(self):
        cache.clear()

    def payload(self, **kw):
        base = {"full_name": "Ada Obi", "email": "Ada@Example.com", "phone": "0800", "password": STRONG}
        base.update(kw)
        return base

    def test_register_success_lowercases_email(self):
        r = post(self.client, "register", self.payload())
        self.assertEqual(r.status_code, 201)
        user = User.objects.get(username="ada@example.com")
        self.assertEqual(user.first_name, "Ada Obi")
        self.assertEqual(user.last_name, "0800")
        self.assertNotEqual(user.password, STRONG)  # stored hashed

    def test_register_rejects_duplicate_email(self):
        post(self.client, "register", self.payload())
        r = post(self.client, "register", self.payload(email="ada@example.com"))
        self.assertEqual(r.status_code, 400)

    def test_register_rejects_bad_email(self):
        self.assertEqual(post(self.client, "register", self.payload(email="not-an-email")).status_code, 400)

    def test_register_rejects_weak_passwords(self):
        for weak in ["short1", "password", "12345678", "ada@example.com"]:
            r = post(self.client, "register", self.payload(password=weak))
            self.assertEqual(r.status_code, 400, weak)

    def test_register_rejects_missing_fields_and_non_json(self):
        self.assertEqual(post(self.client, "register", self.payload(phone="")).status_code, 400)
        r = self.client.post(reverse("register"), "garbage", content_type="application/json")
        self.assertEqual(r.status_code, 400)

    def test_register_is_post_only(self):
        self.assertEqual(self.client.get(reverse("register")).status_code, 405)


class LoginTests(TestCase):
    def setUp(self):
        cache.clear()
        make_user()

    def test_login_with_email_case_insensitive(self):
        r = post(self.client, "login", {"email": "ADA@example.com", "password": STRONG})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get(reverse("current_user")).status_code, 200)

    def test_login_wrong_password(self):
        r = post(self.client, "login", {"email": "ada@example.com", "password": "nope"})
        self.assertEqual(r.status_code, 401)

    def test_login_locks_after_repeated_failures(self):
        for _ in range(5):
            post(self.client, "login", {"email": "ada@example.com", "password": "bad"})
        r = post(self.client, "login", {"email": "ada@example.com", "password": STRONG})
        self.assertEqual(r.status_code, 429)

    def test_me_requires_login_and_logout_works(self):
        self.assertEqual(self.client.get(reverse("current_user")).status_code, 401)
        post(self.client, "login", {"email": "ada@example.com", "password": STRONG})
        post(self.client, "logout", {})
        self.assertEqual(self.client.get(reverse("current_user")).status_code, 401)


class ProfileAndPasswordTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = make_user()

    def test_profile_requires_login(self):
        r = post(self.client, "update_profile", {"full_name": "X", "phone": "1"})
        self.assertEqual(r.status_code, 401)

    def test_profile_update(self):
        self.client.login(username="ada@example.com", password=STRONG)
        r = post(self.client, "update_profile", {"full_name": "Ada N. Obi", "phone": "0900"})
        self.assertEqual(r.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual((self.user.first_name, self.user.last_name), ("Ada N. Obi", "0900"))

    def test_profile_rejects_blank(self):
        self.client.login(username="ada@example.com", password=STRONG)
        self.assertEqual(post(self.client, "update_profile", {"full_name": "", "phone": "1"}).status_code, 400)

    def test_change_password_success_keeps_session(self):
        self.client.login(username="ada@example.com", password=STRONG)
        r = post(self.client, "change_password", {"current_password": STRONG, "new_password": "Another#Pass77"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(self.client.get(reverse("current_user")).status_code, 200)  # still logged in
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Another#Pass77"))

    def test_change_password_wrong_current(self):
        self.client.login(username="ada@example.com", password=STRONG)
        r = post(self.client, "change_password", {"current_password": "wrong", "new_password": "Another#Pass77"})
        self.assertEqual(r.status_code, 400)

    def test_change_password_weak_new(self):
        self.client.login(username="ada@example.com", password=STRONG)
        r = post(self.client, "change_password", {"current_password": STRONG, "new_password": "12345678"})
        self.assertEqual(r.status_code, 400)

    def test_change_password_requires_login(self):
        r = post(self.client, "change_password", {"current_password": "a", "new_password": "b"})
        self.assertEqual(r.status_code, 401)


@override_settings(FRONTEND_URL="https://fastcars.example/site")
class PasswordResetTests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = make_user()

    def test_reset_link_uses_server_setting_not_client_value(self):
        """Regression: a client supplied frontend_url must never reach the email."""
        r = post(self.client, "password_reset_request",
                 {"email": "ada@example.com", "frontend_url": "https://evil.example"})
        self.assertEqual(r.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        body = mail.outbox[0].body
        self.assertIn("https://fastcars.example/site/reset-password.html?", body)
        self.assertNotIn("evil.example", body)

    def test_unknown_email_gets_same_response_and_no_mail(self):
        known = post(self.client, "password_reset_request", {"email": "ada@example.com"})
        unknown = post(self.client, "password_reset_request", {"email": "ghost@example.com"})
        self.assertEqual(known.json(), unknown.json())
        self.assertEqual(len(mail.outbox), 1)

    def _uid_token(self):
        from urllib.parse import parse_qs, urlparse
        post(self.client, "password_reset_request", {"email": "ada@example.com"})
        link = [l for l in mail.outbox[0].body.split() if "reset-password.html" in l][0]
        q = parse_qs(urlparse(link).query)
        return q["uid"][0], q["token"][0]

    def test_reset_confirm_changes_password_and_token_is_single_use(self):
        uid, token = self._uid_token()
        r = post(self.client, "password_reset_confirm", {"uid": uid, "token": token, "password": "Brand#New2026"})
        self.assertEqual(r.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("Brand#New2026"))
        again = post(self.client, "password_reset_confirm", {"uid": uid, "token": token, "password": "Third#Pass2026"})
        self.assertEqual(again.status_code, 400)

    def test_reset_confirm_rejects_bad_token_and_weak_password(self):
        uid, token = self._uid_token()
        self.assertEqual(post(self.client, "password_reset_confirm",
                              {"uid": uid, "token": "bad", "password": "Brand#New2026"}).status_code, 400)
        self.assertEqual(post(self.client, "password_reset_confirm",
                              {"uid": uid, "token": token, "password": "12345678"}).status_code, 400)


class ContactTests(TestCase):
    def test_contact_saved_and_emailed(self):
        r = post(self.client, "contact_message",
                 {"name": "Guest", "email": "g@example.com", "subject": "Hi", "message": "Question"})
        self.assertEqual(r.status_code, 201)
        self.assertEqual(ContactMessage.objects.count(), 1)
        self.assertFalse(ContactMessage.objects.first().is_read)
        self.assertEqual(len(mail.outbox), 1)

    def test_contact_validation(self):
        bad = [
            {"name": "", "email": "g@example.com", "message": "x"},
            {"name": "G", "email": "nope", "message": "x"},
            {"name": "G", "email": "g@example.com", "message": "x" * 5001},
        ]
        for payload in bad:
            self.assertEqual(post(self.client, "contact_message", payload).status_code, 400)
        self.assertEqual(ContactMessage.objects.count(), 0)


class TestimonialTests(TestCase):
    def setUp(self):
        self.user = make_user()

    def test_submit_requires_login(self):
        self.assertEqual(post(self.client, "submit_testimonial", {"message": "Great"}).status_code, 401)

    def test_submitted_testimonial_hidden_until_admin_activates(self):
        self.client.login(username="ada@example.com", password=STRONG)
        self.assertEqual(post(self.client, "submit_testimonial", {"message": "Great service"}).status_code, 201)
        public = Client().get(reverse("testimonials_list")).json()["testimonials"]
        self.assertEqual(public, [])
        Testimonial.objects.update(is_active=True)
        public = Client().get(reverse("testimonials_list")).json()["testimonials"]
        self.assertEqual([t["message"] for t in public], ["Great service"])

    def test_length_limit(self):
        self.client.login(username="ada@example.com", password=STRONG)
        self.assertEqual(post(self.client, "submit_testimonial", {"message": "x" * 1001}).status_code, 400)


class SubscribeTests(TestCase):
    def test_subscribe_flow(self):
        self.assertEqual(post(self.client, "subscribe", {"email": "S@Example.com"}).status_code, 201)
        self.assertEqual(post(self.client, "subscribe", {"email": "s@example.com"}).status_code, 200)
        self.assertEqual(Subscriber.objects.count(), 1)
        self.assertEqual(post(self.client, "subscribe", {"email": "bad"}).status_code, 400)


class SiteContentTests(TestCase):
    def test_site_content_and_contact_info_endpoints(self):
        self.assertEqual(self.client.get(reverse("contact_info")).json(), {"contact": {}})
        SitePage.objects.create(key="about-intro", title="t", content="Hello")
        ContactInfo.objects.create(address="1 Road", phone="123", email="a@b.com", opening_hours="9-5")
        pages = self.client.get(reverse("site_content")).json()["pages"]
        self.assertEqual(pages["about-intro"]["content"], "Hello")
        self.assertEqual(self.client.get(reverse("contact_info")).json()["contact"]["phone"], "123")


class AdminAreaTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser("boss", "boss@example.com", STRONG)
        self.customer = make_user()

    def test_dashboard_is_staff_only(self):
        url = reverse("fastcars_admin_dashboard")
        self.assertEqual(Client().get(url).status_code, 302)  # redirected to admin login
        self.client.login(username="ada@example.com", password=STRONG)
        self.assertIn(self.client.get(url).status_code, (302, 403))
        self.client.logout()
        self.client.login(username="boss", password=STRONG)
        r = self.client.get(url)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["total_users"], 1)  # customers only

    def test_only_one_contact_info_row_can_be_added(self):
        self.client.login(username="boss", password=STRONG)
        self.assertEqual(self.client.get("/admin/accounts/contactinfo/add/").status_code, 200)
        ContactInfo.objects.create(address="x")
        self.assertEqual(self.client.get("/admin/accounts/contactinfo/add/").status_code, 403)

    def test_all_admin_changelists_load(self):
        self.client.login(username="boss", password=STRONG)
        for path in ["accounts/contactmessage", "accounts/testimonial", "accounts/subscriber",
                     "accounts/sitepage", "accounts/contactinfo", "bookings/booking",
                     "vehicles/vehicle", "vehicles/brand", "auth/user"]:
            self.assertEqual(self.client.get(f"/admin/{path}/").status_code, 200, path)
        self.assertEqual(self.client.get("/admin/password_change/").status_code, 200)
