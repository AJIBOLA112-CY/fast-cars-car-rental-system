
from django.urls import path
from . import views

urlpatterns = [
    path("", views.vehicle_list, name="vehicle-list"),
    path("brands/", views.brand_list, name="brand-list"),
]
