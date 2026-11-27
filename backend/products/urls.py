"""Product listing URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("products/listings/", views.create_listing, name="product-create-listing"),
    path("products/listings/available/", views.list_listings, name="product-list-available"),
    path("products/listings/mine/", views.my_listings, name="product-my-listings"),
    path("products/listings/<uuid:listing_id>/", views.listing_detail, name="product-listing-detail"),
]
