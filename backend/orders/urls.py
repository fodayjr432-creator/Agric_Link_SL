"""Order URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("orders/", views.create_order, name="order-create"),
    path("orders/mine/", views.my_orders, name="order-mine"),
    path("orders/farmer/", views.farmer_orders, name="order-farmer"),
    path("orders/all/", views.all_orders, name="order-all"),
    path("orders/<uuid:order_id>/", views.order_detail, name="order-detail"),
    path("orders/<uuid:order_id>/items/<uuid:item_id>/accept/", views.accept_order_item, name="order-accept-item"),
    path("orders/<uuid:order_id>/items/<uuid:item_id>/reject/", views.reject_order_item, name="order-reject-item"),
    path("orders/<uuid:order_id>/cancel/", views.cancel_order, name="order-cancel"),
    path("orders/<uuid:order_id>/transition/", views.transition_order_status, name="order-transition"),
]
