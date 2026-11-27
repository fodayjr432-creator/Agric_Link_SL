"""Payment URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("payments/", views.initiate_payment, name="payment-initiate"),
    path("payments/<uuid:payment_id>/simulate/", views.simulate_payment, name="payment-simulate"),
    path("payments/<uuid:payment_id>/hold/", views.hold_escrow, name="payment-hold-escrow"),
    path("payments/<uuid:payment_id>/release/", views.release_escrow, name="payment-release-escrow"),
    path("payments/<uuid:payment_id>/refund/", views.refund_payment, name="payment-refund"),
    path("payments/<uuid:payment_id>/", views.payment_detail, name="payment-detail"),
    path("payments/order/<uuid:order_id>/", views.payments_by_order, name="payments-by-order"),
]
