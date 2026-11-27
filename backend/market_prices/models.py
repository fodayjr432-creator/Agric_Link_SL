"""Market price intelligence models."""
import uuid
from decimal import Decimal
from django.core.validators import MinValueValidator
from django.db import models
from django.utils.translation import gettext_lazy as _


class MarketPrice(models.Model):
    """A recorded market price observation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product_name = models.CharField(_("product name"), max_length=255)
    location = models.CharField(_("location"), max_length=255)
    price_per_unit = models.DecimalField(
        _("price per unit"), max_digits=12, decimal_places=2,
        validators=[MinValueValidator(Decimal("0"))],
    )
    observation_date = models.DateTimeField(_("observation date"))
    created_at = models.DateTimeField(_("created at"), auto_now_add=True)

    class Meta:
        db_table = "market_prices_marketprice"
        verbose_name = _("market price")
        verbose_name_plural = _("market prices")
        indexes = [
            models.Index(fields=["product_name"], name="market_prices_product_idx"),
            models.Index(fields=["location"], name="market_prices_location_idx"),
            models.Index(fields=["observation_date"], name="market_prices_date_idx"),
        ]

    def __str__(self):
        return f"{self.product_name} @ {self.location}: {self.price_per_unit}"
