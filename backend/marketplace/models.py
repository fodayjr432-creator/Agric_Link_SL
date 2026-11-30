"""Read-only marketplace views mapped onto ``agrilink`` SQL views.

These are ``managed = False`` models over the database views
``v_active_listings_market`` and ``v_order_fulfilment_summary`` (design doc
§1.22). They are read-only; Django never writes to them.
"""
from django.db import models
from django.utils.translation import gettext_lazy as _


class ActiveListingsMarket(models.Model):
    """Read-only mapping of ``agrilink.v_active_listings_market``."""

    listing_id = models.UUIDField(primary_key=True, db_column="listing_id")
    product_name = models.CharField(max_length=150, db_column="product_name")
    category_name = models.CharField(max_length=80, db_column="category_name")
    quantity_available = models.DecimalField(max_digits=14, decimal_places=3, db_column="quantity_available")
    unit = models.CharField(max_length=30, db_column="unit")
    price_per_unit = models.DecimalField(max_digits=14, decimal_places=2, db_column="price_per_unit")
    currency_code = models.CharField(max_length=3, db_column="currency_code")
    collection_location = models.TextField(db_column="collection_location")
    is_active = models.BooleanField(db_column="is_active")
    created_at = models.DateTimeField(db_column="created_at")
    updated_at = models.DateTimeField(db_column="updated_at")
    farmer_id = models.UUIDField(db_column="farmer_id")
    farmer_name = models.CharField(max_length=160, db_column="farmer_name")
    farmer_phone = models.CharField(max_length=25, db_column="farmer_phone")
    farmer_district = models.CharField(max_length=100, db_column="farmer_district")
    farmer_community = models.CharField(max_length=140, null=True, blank=True, db_column="farmer_community")
    farm_location = models.TextField(db_column="farm_location")
    latest_market_price = models.DecimalField(max_digits=14, decimal_places=2, null=True, blank=True, db_column="latest_market_price")
    market_observation_date = models.DateField(null=True, blank=True, db_column="market_observation_date")
    market_price_verified = models.BooleanField(null=True, blank=True, db_column="market_price_verified")
    pct_diff_vs_market = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, db_column="pct_diff_vs_market")

    class Meta:
        managed = False
        db_table = "v_active_listings_market"
        verbose_name = _("active listings market")
        verbose_name_plural = _("active listings market")


class OrderFulfilmentSummary(models.Model):
    """Read-only mapping of ``agrilink.v_order_fulfilment_summary``."""

    order_id = models.UUIDField(primary_key=True, db_column="order_id")
    order_reference = models.CharField(max_length=40, db_column="order_reference")
    order_status = models.CharField(max_length=30, db_column="order_status")
    placed_at = models.DateTimeField(db_column="placed_at")
    buyer_id = models.UUIDField(db_column="buyer_id")
    buyer_name = models.CharField(max_length=160, db_column="buyer_name")
    buyer_district = models.CharField(max_length=100, db_column="buyer_district")
    fulfilment_id = models.UUIDField(db_column="fulfilment_id")
    farmer_id = models.UUIDField(db_column="farmer_id")
    farmer_name = models.CharField(max_length=160, db_column="farmer_name")
    farmer_district = models.CharField(max_length=100, db_column="farmer_district")
    fulfilment_status = models.CharField(max_length=30, db_column="fulfilment_status")
    fulfilment_subtotal = models.DecimalField(max_digits=14, decimal_places=2, db_column="fulfilment_subtotal")
    currency_code = models.CharField(max_length=3, db_column="currency_code")
    item_count = models.IntegerField(db_column="item_count")
    total_quantity = models.DecimalField(max_digits=14, decimal_places=3, db_column="total_quantity")
    payment_id = models.UUIDField(null=True, blank=True, db_column="payment_id")
    payment_status = models.CharField(max_length=20, null=True, blank=True, db_column="payment_status")
    escrow_held = models.BooleanField(null=True, blank=True, db_column="escrow_held")
    escrow_released = models.BooleanField(null=True, blank=True, db_column="escrow_released")
    payment_is_simulated = models.BooleanField(null=True, blank=True, db_column="payment_is_simulated")
    escrow_held_sle = models.DecimalField(max_digits=14, decimal_places=2, db_column="escrow_held_sle")
    escrow_released_sle = models.DecimalField(max_digits=14, decimal_places=2, db_column="escrow_released_sle")
    escrow_refunded_sle = models.DecimalField(max_digits=14, decimal_places=2, db_column="escrow_refunded_sle")

    class Meta:
        managed = False
        db_table = "v_order_fulfilment_summary"
        verbose_name = _("order fulfilment summary")
        verbose_name_plural = _("order fulfilment summaries")