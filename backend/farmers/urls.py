"""Farmer URL routing (profile management only)."""
from django.urls import path

from . import views

urlpatterns = [
    path("farmers/profile/", views.create_profile, name="farmer-create-profile"),
    path("farmers/profile/me/", views.profile, name="farmer-profile-me"),
]
