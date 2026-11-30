"""Product and listing models.

Mapped onto ``agrilink.product_categories``, ``agrilink.product_listings`` and
``agrilink.listing_images`` (``managed = False``). The live schema uses a
``category_id`` foreign key (not a category string); the category lookup lives
in ``ProductCategory``.
"""
import uuid
from decimal import Decimal

from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from farmers.models import FarmerProfile


class ProductCategory(models.Model):
    """Reference table ``agrilink.product_categories`` (read-only)."""

    category_id = models.SmallIntegerField(primary_key=True, db_column="category_id")
    category_name = models.CharField(max_length=80, db_column="category_name")
    description = models.TextField(null=True, blank=True, db_column="description")
    is_active = models.BooleanField(default=True, db_column="is_active")
    created_at = models.DateTimeField(db_column="created_at")

    class Meta:
        managed = False
        db_table = "product_categories"
        verbose_name = _("product category")
        verbose_name_plural = _("product categories")

    def __str__(self):
        return self.category_name


class ProductListing(models.Model):
    """Agricultural produce listing created by a farmer."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False, db_column="listing_id")
    farmer = models.ForeignKey(
        FarmerProfile, on_delete=models.PROTECT, related_name="listings", db_column="farmer_id"
    )
    category = models.ForeignKey(
        ProductCategory, on_delete=models.PROTECT, related_name="listings", db_column="category_id"
    )
    product_name = models.CharField(max_length=150, db_column="product_name")
    quantity_available = models.DecimalField(
        max_digits=14, decimal_places=3, db_column="quantity_available"
    )
    unit = models.CharField(max_length=30, db_column="unit")
    price_per_unit = models.DecimalField(max_digits=14, decimal_places=2, db_column="price_per_unit")
    currency_code = models.CharField(max_length=3, default="SLE", db_column="currency_code")
    description = models.TextField(default="", db_column="description")
    collection_location = models.TextField(db_column="collection_location")
    is_active = models.BooleanField(default=True, db_column="is_active")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")
    updated_at = models.DateTimeField(default=timezone.now, db_column="updated_at")

    class Meta:
        managed = False
        db_table = "product_listings"
        verbose_name = _("product listing")
        verbose_name_plural = _("product listings")

    def __str__(self):
        return f"{self.product_name} ({self.quantity_available} {self.unit})"

    @property
    def is_available(self):
        return self.is_active and self.quantity_available > 0

    def deduct_stock(self, quantity):
        if quantity < 0:
            raise ValueError("Deduction quantity must be non-negative")
        if quantity > self.quantity_available:
            raise ValueError(
                f"Insufficient stock: requested {quantity}, available {self.quantity_available}"
            )
        self.quantity_available = Decimal(str(self.quantity_available)) - Decimal(str(quantity))
        self.save(update_fields=["quantity_available"])

    def restock(self, quantity):
        if quantity < 0:
            raise ValueError("Restock quantity must be non-negative")
        self.quantity_available = Decimal(str(self.quantity_available)) + Decimal(str(quantity))
        self.save(update_fields=["quantity_available"])


class ListingImage(models.Model):
    """Read/write mapping of ``agrilink.listing_images`` (``managed=False``)."""

    image_id = models.BigIntegerField(primary_key=True, db_column="image_id")
    listing = models.ForeignKey(
        ProductListing, on_delete=models.CASCADE, related_name="images", db_column="listing_id"
    )
    image_url = models.TextField(db_column="image_url")
    display_order = models.SmallIntegerField(default=1, db_column="display_order")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")

    class Meta:
        managed = False
        db_table = "listing_images"
        verbose_name = _("listing image")
        verbose_name_plural = _("listing images")

    def __str__(self):
        return f"ListingImage({self.listing_id}:{self.display_order})"