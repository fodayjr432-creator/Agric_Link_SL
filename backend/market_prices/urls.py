"""Market price URL routing."""
from django.urls import path

from . import views

urlpatterns = [
    path("market-prices/", views.record_price, name="market-price-record"),
    path("market-prices/list/", views.list_prices, name="market-price-list"),
    path("market-prices/product/<str:product_name>/", views.prices_by_product, name="market-price-by-product"),
    path("market-prices/location/<str:location>/", views.prices_by_location, name="market-price-by-location"),
    path("market-prices/compare/<str:product_name>/", views.compare_prices, name="market-price-compare"),
    path("market-prices/average/<str:product_name>/", views.average_price, name="market-price-average"),
]
