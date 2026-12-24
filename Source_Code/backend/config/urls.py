
from django.contrib import admin
from django.urls import include, path

from accounts.admin_dashboard import admin_stats_dashboard

urlpatterns = [
    path(
        "admin/fastcars-dashboard/",
        admin.site.admin_view(admin_stats_dashboard),
        name="fastcars_admin_dashboard",
    ),
    path("admin/", admin.site.urls),
    path("api/accounts/", include("accounts.urls")),
    path("api/bookings/", include("bookings.urls")),
    path("api/vehicles/", include("vehicles.urls")),
]
