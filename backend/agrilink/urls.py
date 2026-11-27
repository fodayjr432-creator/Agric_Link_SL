"""AgriLink SL project URL configuration."""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include("accounts.urls")),
    path("api/", include("farmers.urls")),
    path("api/", include("buyers.urls")),
    path("api/", include("transporters.urls")),
    path("api/", include("products.urls")),
    path("api/", include("marketplace.urls")),
    path("api/", include("orders.urls")),
    path("api/", include("payments.urls")),
    path("api/", include("deliveries.urls")),
    path("api/", include("market_prices.urls")),
    path("api/", include("notifications.urls")),
    path("api/", include("reports.urls")),
]
