"""Market price intelligence models (mapped onto ``agrilink.market_prices``)."""
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

CURRENCY_SLE = "SLE"


class MarketPrice(models.Model):
    """A recorded market price observation."""

    id = models.BigIntegerField(primary_key=True, db_column="market_price_id")
    product_name = models.CharField(max_length=150, db_column="product_name")
    location = models.CharField(max_length=180, db_column="location")
    price_per_unit = models.DecimalField(max_digits=14, decimal_places=2, db_column="price_per_unit")
    currency_code = models.CharField(max_length=3, default=CURRENCY_SLE, db_column="currency_code")
    unit = models.CharField(max_length=30, db_column="unit")
    observation_date = models.DateField(db_column="observation_date")
    entered_by = models.ForeignKey(
        "accounts.User", on_delete=models.SET_NULL, null=True, blank=True, related_name="+", db_column="entered_by"
    )
    is_verified = models.BooleanField(default=False, db_column="is_verified")
    created_at = models.DateTimeField(default=timezone.now, db_column="created_at")

    class Meta:
        managed = False
        db_table = "market_prices"
        verbose_name = _("market price")
        verbose_name_plural = _("market prices")

    def __str__(self):
        return f"{self.product_name} @ {self.location}: {self.price_per_unit}"