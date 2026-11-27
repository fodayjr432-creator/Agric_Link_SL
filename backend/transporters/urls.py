"""Transporter URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("transporters/profile/", views.create_profile, name="transporter-create-profile"),
    path("transporters/profile/me/", views.profile, name="transporter-profile-me"),
    path("transporters/availability/", views.availability, name="transporter-availability"),
    path("transporters/available/", views.available_transporters, name="transporters-available"),
]
