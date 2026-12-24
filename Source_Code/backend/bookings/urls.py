
from django.urls import path
from . import views

app_name = "bookings"

urlpatterns = [
    path("", views.create_booking, name="create_booking"),
     path("mine/", views.my_bookings, name="my_bookings"),
     path("delete/<int:booking_id>/", views.delete_booking, name="delete_booking"),
]
