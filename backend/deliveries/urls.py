"""Delivery URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("deliveries/", views.create_delivery_request, name="delivery-create"),
    path("deliveries/<uuid:delivery_id>/assign/", views.assign_transporter, name="delivery-assign"),
    path("deliveries/<uuid:delivery_id>/pickup/", views.schedule_pickup, name="delivery-pickup"),
    path("deliveries/<uuid:delivery_id>/collected/", views.mark_collected, name="delivery-collected"),
    path("deliveries/<uuid:delivery_id>/in-transit/", views.mark_in_transit, name="delivery-in-transit"),
    path("deliveries/<uuid:delivery_id>/delivered/", views.mark_delivered, name="delivery-delivered"),
    path("deliveries/<uuid:delivery_id>/failed/", views.mark_failed, name="delivery-failed"),
    path("deliveries/<uuid:delivery_id>/cancel/", views.cancel_delivery, name="delivery-cancel"),
    path("deliveries/<uuid:delivery_id>/confirm/", views.confirm_delivery, name="delivery-confirm-buyer"),
    path("deliveries/<uuid:delivery_id>/", views.delivery_detail, name="delivery-detail"),
    path("deliveries/order/<uuid:order_id>/", views.deliveries_by_order, name="deliveries-by-order"),
    path("deliveries/transporter/<uuid:transporter_id>/", views.deliveries_by_transporter, name="deliveries-by-transporter"),
    path("deliveries/pending-assignment/", views.pending_assignment, name="deliveries-pending"),
]
