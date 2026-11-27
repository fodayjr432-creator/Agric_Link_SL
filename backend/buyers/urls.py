"""Buyer URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("buyers/profile/", views.create_profile, name="buyer-create-profile"),
    path("buyers/profile/me/", views.profile, name="buyer-profile-me"),
    path("buyers/orders/", views.order_history, name="buyer-order-history"),
    path("buyers/search/", views.search_buyers, name="buyer-search"),
]
