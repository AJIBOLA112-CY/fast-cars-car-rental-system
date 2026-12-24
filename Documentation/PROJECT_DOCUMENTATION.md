# FAST CARS — Car Rental Booking System
Project documentation (eProject: Python-R, Car Rental Booking System)

> Fill in the bracketed items (batch, group, team names, login passwords you chose) before submitting.

## 1. Problem definition
FAST CARS handled customer queries and bookings by telephone and walk-ins, so vehicles were not fully utilised and reach was limited. This project is a website where guests can browse cars, customers can register and book, and the admin manages the whole business.

## 2. Technology
| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript (static pages in `frontend/`) |
| Backend | Python 3, Django 5.2+ (JSON API in `backend/`) |
| Database | SQLite (`backend/db.sqlite3`) |
| Admin | Django Admin (`/admin/`) plus a custom dashboard (`/admin/fastcars-dashboard/`) |

## 3. Requirement checklist (from the specification)

### Guest users
| Requirement | Where it is implemented | Status |
|---|---|---|
| View website and rental car information | `index.html`, `cars.html`, `car-details.html`, `about.html` (cars come from `GET /api/vehicles/`) | Done |
| Inquiry through Contact Us page | `contact.html` → `POST /api/accounts/contact/` → stored as ContactMessage + emailed | Done |

### Registered users
| Requirement | Where | Status |
|---|---|---|
| Register through a registration page | `register.html` → `POST /api/accounts/register/` | Done |
| Log in with valid email and password | `login.html` → `POST /api/accounts/login/` (5 failed attempts lock for 15 min) | Done |
| Recover own password | `forgot-password.html` → emailed one-time link → `reset-password.html` | Done |
| Car booking | `car-details.html` → `POST /api/bookings/` | Done |
| View booking history | `dashboard.html` → `GET /api/bookings/mine/` | Done |
| Update profile | `dashboard.html` → `POST /api/accounts/profile/` | **Added** |
| Update password | `dashboard.html` → `POST /api/accounts/password/change/` | **Added** |
| Post testimonials | `index.html` → `POST /api/accounts/testimonials/submit/` | Done |
| View testimonials | `index.html` → `GET /api/accounts/testimonials/` | Done |
| Logout | `POST /api/accounts/logout/` | Done |

### Admin (Django Admin at `/admin/`)
| Requirement | Where | Status |
|---|---|---|
| Log in through login page | Django admin login; link added on `login.html` | Done |
| Create / manage vehicle brands | Admin → Vehicles → Brands | Done |
| Post / manage vehicles | Admin → Vehicles → Vehicles | Done |
| Manage bookings (confirm, cancel) | Admin → Bookings → actions *Confirm*, *Cancel*, *Mark completed* | **Added** |
| Manage testimonials (active / inactive) | Admin → Testimonials (tick *Is active*, or bulk actions) | Done |
| Manage Contact Us queries | Admin → Contact messages (read / unread tracking) | **Improved** |
| View registered users | Admin → Users | Done |
| Update page content | Admin → Site pages (About and Contact text) | **Added** |
| Update Contact Us details | Admin → Contact us details (address, phone, email, hours) | **Added** |
| Manage subscribers | Admin → Subscribers | Done |
| Dashboard with counts | `/admin/fastcars-dashboard/` (users, bookings by status, vehicles, subscribers, queries, pending testimonials) | **Extended** |
| Change own password | Admin → *Change password* | Done |
| Logout | Admin → *Log out* | Done |

## 4. Business rules enforced by the server
1. Booking needs a logged-in user; the customer email always comes from the account.
2. **Prices are calculated on the server** from the vehicle's `price_per_day`. Anything the browser sends as a price is ignored.
3. Service fee = 5% of the subtotal. Rental days = return date − pickup date.
4. Pickup date cannot be in the past; return must be after pickup; maximum 90 days.
5. A vehicle that is switched off (`available = False`) cannot be booked.
6. **No double booking**: dates may not overlap an existing *pending* or *confirmed* booking for the same car. Back-to-back bookings (return day = next pickup day) are allowed. Cancelled bookings free the dates.
7. Passwords follow Django's validators (min. 8 characters, not common, not all digits, not similar to name/email).
8. Testimonials start **inactive** and only appear after the admin activates them.
9. Password-reset links are built from the server setting `FRONTEND_URL`, never from data sent by the browser.

## 5. Booking algorithm
```
receive booking request
if user not logged in            -> 401
validate name, phone, locations  -> 400 if missing or too long
parse pickup_date, return_date   -> 400 if invalid
if pickup < today                -> 400
if return <= pickup              -> 400
days = return - pickup ; if days > 90 -> 400
find vehicle by id (or exact name)    -> 404 if none
if vehicle.available is False         -> 409
subtotal = price_per_day * days
fee      = subtotal * 5%
total    = subtotal + fee
begin transaction
    if a pending/confirmed booking overlaps [pickup, return) -> 409
    save booking with status "pending" and reference FC-XXXXXXXXXX
commit
return reference, status and the server-calculated amounts
```

## 6. Database design (ER diagram)
```mermaid
erDiagram
    USER ||--o{ BOOKING : makes
    USER ||--o{ TESTIMONIAL : writes
    BRAND ||--o{ VEHICLE : has
    VEHICLE ||..o{ BOOKING : "booked by name"
    USER { int id PK
           string username "email"
           string first_name "full name"
           string last_name "phone"
           string email
           bool is_staff }
    BRAND { int id PK
            string name UK
            text description }
    VEHICLE { int id PK
              string name
              int brand_id FK
              decimal price_per_day
              string image_url
              string transmission
              int seats
              string fuel_type
              string vehicle_type
              bool available }
    BOOKING { int id PK
              int customer_id FK
              string vehicle
              decimal vehicle_price
              string customer_name
              string customer_phone
              string pickup_location
              string return_location
              date pickup_date
              date return_date
              int rental_days
              decimal subtotal
              decimal service_fee
              decimal total_price
              string status "pending|confirmed|completed|cancelled"
              string booking_reference UK }
    TESTIMONIAL { int id PK
                  int customer_id FK
                  text message
                  bool is_active }
    CONTACTMESSAGE { int id PK
                     string name
                     string email
                     string subject
                     text message
                     bool is_read }
    SUBSCRIBER { int id PK
                 string email UK
                 bool is_active }
    SITEPAGE { int id PK
               string key UK
               string title
               text content }
    CONTACTINFO { int id PK
                  string address
                  string phone
                  string email
                  string opening_hours }
```
Note: `BOOKING.vehicle` stores the car name as it was at booking time (so history stays correct if a car is later renamed or removed); it is matched to `VEHICLE.name` when a booking is created.

## 7. API summary
| Method | URL | Login needed | Purpose |
|---|---|---|---|
| GET | `/api/accounts/csrf/` | no | get CSRF token |
| POST | `/api/accounts/register/` | no | create account |
| POST | `/api/accounts/login/` · `/logout/` | no / yes | session login and logout |
| GET | `/api/accounts/me/` | yes | current customer |
| POST | `/api/accounts/profile/` | yes | update name and phone |
| POST | `/api/accounts/password/change/` | yes | change password |
| POST | `/api/accounts/password-reset/request/` · `/confirm/` | no | password recovery |
| POST | `/api/accounts/contact/` | no | contact query |
| GET / POST | `/api/accounts/testimonials/` · `/testimonials/submit/` | no / yes | view / post testimonials |
| POST | `/api/accounts/subscribe/` | no | newsletter |
| GET | `/api/accounts/site-content/` · `/contact-info/` | no | admin-edited content |
| GET | `/api/vehicles/` | no | available vehicles |
| POST | `/api/bookings/` | yes | create booking |
| GET | `/api/bookings/mine/` | yes | booking history |

## 8. Login credentials
| Role | Login | Password |
|---|---|---|
| Admin (existing account) | `alex` at `http://127.0.0.1:8001/admin/` | [the password you set] |
| Demo admin (optional) | `fastcars_admin` | `Admin#2026` |
| Demo customer (optional) | `customer@fastcars.test` | `Customer#2026` |

The two demo accounts are created only if you run `python manage.py seed_demo_data --demo-users`. Remove or change them before any real deployment.

## 9. Testing
**Automated (50 tests):** `cd backend && python manage.py test`
Covers registration rules, login and lockout, profile and password change, password reset (including the phishing regression), contact form, testimonial approval flow, subscribers, booking creation, price tampering, date rules, double booking, per-user history, CSRF, admin confirm/cancel actions, admin page access and the seed command.

**Manual checklist**
- [ ] Guest can open Home, Cars, Car details, About, Contact without logging in
- [ ] Contact form shows success and the query appears in Admin → Contact messages
- [ ] Register → log in → dashboard shows the customer name
- [ ] Wrong password five times → lockout message
- [ ] Forgot password → link printed in the Django terminal → reset → log in with the new password
- [ ] Dashboard: change name/phone, change password
- [ ] Book a car → booking appears as *Pending* in dashboard and in Admin → Bookings
- [ ] Book the same car for overlapping dates from another account → refused
- [ ] Admin: confirm a booking → customer dashboard shows *Confirmed*; cancel → dates free again
- [ ] Admin: activate a testimonial → it appears on the home page
- [ ] Admin: edit *about-intro* page text and the contact details → visible on About and Contact
- [ ] Admin dashboard shows the counts
- [ ] Admin can change own password and log out

## 10. Final submission checklist (from the eProject readme)
- [ ] Complete source code (`backend/`, `frontend/`)
- [ ] This documentation including login credentials (section 8)
- [ ] Database backup (`database_backup/`)
- [ ] ZIP name shows Batch, Group and Project Title, e.g. `[Batch]_[Group]_CarRentalBookingSystem.zip`
- [ ] Remaining report parts your team must write: Certificate of Completion, Project Plan, GUI Standards Document, Interface Design Document, Task Sheet, Project Review and Monitoring Report (this file already covers problem definition, requirements, ER diagram, algorithms and testing)

## 11. Known limitations
- Emails are printed to the Django terminal (console backend). Configure SMTP before real use.
- SQLite is fine for the project; use PostgreSQL/MySQL for production.
- Online payment is not part of the specification and is not implemented.
- The customer's phone number is stored in Django's `last_name` field to avoid a separate profile table.
- The login lockout counter is kept in server memory, so it resets when the server restarts.
