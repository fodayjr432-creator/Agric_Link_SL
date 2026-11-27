"""Marketplace URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("marketplace/listings/", views.marketplace_listings, name="marketplace-listings"),
    path("marketplace/listings/<uuid:listing_id>/", views.marketplace_listing_detail, name="marketplace-listing-detail"),
]
