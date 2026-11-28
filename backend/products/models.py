"""Product and listing management models."""
import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models import Q
from django.utils.translation import gettext_lazy as _

from core.constants import MEASUREMENT_UNITS, PRODUCT_CATEGORIES


class ProductListing(models.Model):
    """Agricultural produce listing created by a farmer."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    farmer = models.ForeignKey(
        "farmers.FarmerProfile",
        on_delete=models.PROTECT,
        related_name="listings",
    )
    product_name = models.CharField(_("product name"), max_length=255)
    category = models.CharField(
        _("category"),
        max_length=50,
        choices=[(c, c) for c in PRODUCT_CATEGORIES],
    )
    quantity_available = models.DecimalField(
        _("quantity available"),
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
        help_text="Must be non-negative",
    )
    unit = models.CharField(
        _("unit"),
        max_length=30,
        choices=[(u, u) for u in MEASUREMENT_UNITS],
    )
    price_per_unit = models.DecimalField(
        _("price per unit"),
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    description = models.TextField(_("description"), blank=True)
    collection_location = models.CharField(_("collection location"), max_length=255)
    is_active = models.BooleanField(_("is active"), default=True)
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)
    updated_at = models.DateTimeField(_("updated at"), auto_now=True)

    class Meta:
        db_table = "products_productlisting"
        verbose_name = _("product listing")
        verbose_name_plural = _("product listings")
        indexes = [
            models.Index(fields=["farmer"], name="products_listing_farmer_idx"),
            models.Index(fields=["is_active"], name="products_listing_active_idx"),
            models.Index(fields=["category"], name="products_listing_category_idx"),
            models.Index(fields=["collection_location"], name="products_listing_location_idx"),
            models.Index(fields=["price_per_unit"], name="products_listing_price_idx"),
        ]
        constraints = [
            models.CheckConstraint(condition=Q(quantity_available__gte=0), name="product_listing_quantity_nonnegative"),
            models.CheckConstraint(condition=Q(price_per_unit__gte=0), name="product_listing_price_nonnegative"),
        ]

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
        self.save(update_fields=["quantity_available", "updated_at"])

    def restock(self, quantity):
        if quantity < 0:
            raise ValueError("Restock quantity must be non-negative")
        self.quantity_available = Decimal(str(self.quantity_available)) + Decimal(str(quantity))
        self.save(update_fields=["quantity_available", "updated_at"])
