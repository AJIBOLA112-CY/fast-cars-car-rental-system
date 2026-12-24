"""
seed_demo_data
--------------
Loads the demo catalogue and default page content. Safe to run repeatedly:
anything that already exists is left untouched, so admin edits are never
overwritten.

    python manage.py seed_demo_data
    python manage.py seed_demo_data --demo-users     (also creates test logins)

Why this exists: the booking API takes the price from the database, so every
car shown on the website must also exist as a Vehicle row.
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from accounts.models import ContactInfo, SitePage
from vehicles.models import Brand, Vehicle

# (name, brand, description, price_per_day NGN, image path, seats, fuel, type)
VEHICLES = [
    ('Premium Sedan', 'FAST CARS Fleet', 'Experience a smooth, comfortable and reliable driving experience with our premium sedan.', 50000, 'images/car1.jpg', 5, 'Petrol', 'Sedan'),
    ('Luxury SUV', 'FAST CARS Fleet', 'Enjoy extra space, comfort and confidence with our premium luxury SUV.', 75000, 'images/car2.jpg', 7, 'Petrol', 'SUV'),
    ('Sports Car', 'FAST CARS Fleet', 'Enjoy a powerful and exciting driving experience with our premium sports car.', 100000, 'images/car3.jpg', 2, 'Petrol', 'Sports'),
    ('Mercedes-Benz S-Class', 'Mercedes-Benz', 'Travel in luxury and comfort with the Mercedes-Benz S-Class, designed for a premium driving experience.', 150000, 'images/car5.jpg', 5, 'Petrol', 'Luxury'),
    ('Range Rover Sport', 'Land Rover', 'Experience premium comfort, powerful performance and confident handling with the Range Rover Sport.', 180000, 'images/car6.jpg', 5, 'Petrol', 'SUV'),
    ('BMW M4', 'BMW', 'Enjoy a dynamic and exciting driving experience with the powerful BMW M4.', 140000, 'images/car7.jpg', 4, 'Petrol', 'Sports'),
    ('Toyota Prado', 'Toyota', 'A spacious and dependable SUV built for comfortable city driving and longer journeys.', 120000, 'images/car8.jpg', 7, 'Petrol', 'SUV'),
    ('Lexus LX 600', 'Lexus', 'Experience refined luxury, spacious seating and premium comfort with the Lexus LX 600.', 200000, 'images/car9.jpg', 7, 'Petrol', 'Luxury'),
    ('Mercedes-Benz GLE', 'Mercedes-Benz', 'Enjoy a premium combination of comfort, technology and SUV capability with the Mercedes-Benz GLE.', 130000, 'images/car10.jpg', 5, 'Petrol', 'SUV'),
    ('Toyota Camry', 'Toyota', 'A comfortable and reliable sedan suitable for everyday trips, business travel and city driving.', 70000, 'images/car11.jpg', 5, 'Petrol', 'Sedan'),
    ('BMW X5', 'BMW', 'Combine luxury, space and performance with the premium BMW X5 SUV.', 145000, 'images/car12.jpg', 5, 'Petrol', 'SUV'),
    ('Porsche 911', 'Porsche', 'Enjoy an unforgettable sports-car experience with the iconic Porsche 911.', 220000, 'images/car13.jpg', 2, 'Petrol', 'Sports'),
    ('Mercedes-Benz G-Class', 'Mercedes-Benz', 'Experience bold design, luxury and commanding road presence with the Mercedes-Benz G-Class.', 250000, 'images/car14.jpg', 5, 'Petrol', 'Luxury'),
]

# Default editable page blocks. The frontend replaces the text of any element
# with a matching data-content="<key>" attribute.
PAGES = [
    ("about-intro", "About - introduction",
     "FAST CARS makes premium vehicle rental simple, convenient and reliable. "
     "Whether you're travelling for business, exploring the city or planning "
     "your next adventure, we're here to help you find the right vehicle."),
    ("about-who-1", "About - who we are (1)",
     "FAST CARS is a modern car rental platform designed to make finding and "
     "renting a vehicle easier."),
    ("about-who-2", "About - who we are (2)",
     "Our platform gives customers access to a collection of vehicles across "
     "different categories, allowing them to explore available options and "
     "choose a vehicle that fits their needs."),
    ("contact-intro", "Contact - introduction",
     "Send your question about vehicles, bookings, or your account."),
]

DEFAULT_CONTACT = {
    "address": "Lagos, Nigeria",
    "phone": "+234 000 000 0000",
    "email": "info@fastcars.local",
    "opening_hours": "Mon-Sat, 8:00 AM - 6:00 PM",
}


class Command(BaseCommand):
    help = "Create the demo vehicle catalogue, page content and contact details."

    def add_arguments(self, parser):
        parser.add_argument(
            "--demo-users",
            action="store_true",
            help="Also create a demo customer and a demo admin for testing.",
        )

    def handle(self, *args, **options):
        added = 0
        for name, brand_name, desc, price, image, seats, fuel, vtype in VEHICLES:
            brand, _ = Brand.objects.get_or_create(name=brand_name)
            _, created = Vehicle.objects.get_or_create(
                name=name,
                defaults={
                    "brand": brand,
                    "description": desc,
                    "price_per_day": price,
                    "image_url": image,
                    "seats": seats,
                    "fuel_type": fuel,
                    "vehicle_type": vtype,
                },
            )
            added += int(created)
        self.stdout.write(f"Vehicles added: {added} (existing ones left unchanged)")

        pages = 0
        for key, title, content in PAGES:
            _, created = SitePage.objects.get_or_create(
                key=key, defaults={"title": title, "content": content}
            )
            pages += int(created)
        self.stdout.write(f"Page blocks added: {pages}")

        if not ContactInfo.objects.exists():
            ContactInfo.objects.create(**DEFAULT_CONTACT)
            self.stdout.write("Default contact details created.")

        if options["demo_users"]:
            self._demo_users()

    def _demo_users(self):
        """Create test logins (documented in docs/PROJECT_DOCUMENTATION.md)."""
        if not User.objects.filter(username="customer@fastcars.test").exists():
            u = User.objects.create_user(
                "customer@fastcars.test", "customer@fastcars.test",
                "Customer#2026", first_name="Demo Customer",
            )
            u.last_name = "08000000000"
            u.save(update_fields=["last_name"])
            self.stdout.write("Demo customer: customer@fastcars.test / Customer#2026")
        if not User.objects.filter(username="fastcars_admin").exists():
            User.objects.create_superuser(
                "fastcars_admin", "admin@fastcars.test", "Admin#2026"
            )
            self.stdout.write("Demo admin: fastcars_admin / Admin#2026")
