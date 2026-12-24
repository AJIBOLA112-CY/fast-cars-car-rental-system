# Manual smoke script (run: python check_accounts_manual.py). Renamed from test_accounts.py so that
# "manage.py test" no longer executes it against the real database.

import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import authenticate
from django.contrib.auth.models import User

email = "testcustomer@example.com"
password = "TestPass123!"

# Remove the test account if it already exists.
User.objects.filter(username=email).delete()

# Create a customer using Django's secure password hashing.
user = User.objects.create_user(
    username=email,
    email=email,
    password=password,
    first_name="Test Customer",
)

print("Account created:", user.email)
print("Password stored as hash:", user.password != password)

# Verify that Django can authenticate the customer.
authenticated_user = authenticate(
    username=email,
    password=password,
)

print("Login successful:", authenticated_user is not None)

# Clean up the test account.
user.delete()
print("Test account removed.")
