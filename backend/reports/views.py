"""Reports views (administration and reporting)."""
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from decimal import Decimal
from django.db.models import Sum

from accounts.permissions import IsAdministrator
from accounts.models import User
from products.models import ProductListing
from orders.models import Order
from payments.models import Payment


@api_view(["GET"])
@permission_classes([IsAdministrator])
def generate_report(request):
    total_farmers = User.objects.filter(role_ref__role_code__iexact="FARMER").count()
    total_buyers = User.objects.filter(role_ref__role_code__iexact="BUYER").count()
    total_transporters = User.objects.filter(role_ref__role_code__iexact="TRANSPORTER").count()
    total_active_listings = ProductListing.objects.filter(
        is_active=True, quantity_available__gt=0
    ).count()
    total_orders = Order.objects.count()
    completed_orders = Order.objects.filter(status="Completed").count()
    pending_orders = Order.objects.filter(status="Pending").count()
    total_recorded_sales = (
        Order.objects.filter(status="Completed")
        .aggregate(total=Sum("total_value"))["total"]
        or Decimal("0.00")
    )
    total_successful_payments = Payment.objects.filter(status="Successful").count()
    delivered = Order.objects.filter(status="Delivered").count()
    completion_rate = (completed_orders / total_orders * 100) if total_orders else 0.0

    return Response({
        "total_registered_farmers": total_farmers,
        "total_registered_buyers": total_buyers,
        "total_transporters": total_transporters,
        "total_active_listings": total_active_listings,
        "total_orders": total_orders,
        "completed_orders": completed_orders,
        "pending_orders": pending_orders,
        "total_recorded_sales": str(total_recorded_sales),
        "total_successful_simulated_payments": total_successful_payments,
        "delivery_performance": {
            "total_orders": total_orders,
            "delivered": delivered,
            "completed": completed_orders,
            "completion_rate": completion_rate,
        },
    })
