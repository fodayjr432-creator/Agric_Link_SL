"""Market price intelligence service."""
from django.db import transaction

from core.validators import require_non_empty, require_positive_number
from core.exceptions import BusinessRuleError
from accounts.services import AccountService
from core.audit import record_activity
from .models import MarketPrice


class MarketPriceService:
    @staticmethod
    @transaction.atomic
    def record_price(product_name, location, price_per_unit, actor_id, observation_date=None):
        actor = AccountService.get_user(actor_id)
        if actor is None or not actor.is_active or not (actor.is_farmer() or actor.is_admin()):
            raise BusinessRuleError("Only an active farmer or administrator can record market prices")
        product_name = require_non_empty(product_name, "product_name")
        location = require_non_empty(location, "location")
        price_per_unit = require_positive_number(price_per_unit, "price_per_unit")
        if observation_date is None:
            from django.utils import timezone
            observation_date = timezone.now().date()
        elif isinstance(observation_date, __import__("datetime").datetime):
            observation_date = observation_date.date()
        price = MarketPrice.objects.create(
            product_name=product_name,
            location=location,
            price_per_unit=price_per_unit,
            observation_date=observation_date,
            entered_by=actor,
        )
        record_activity(actor.id, "market_price_recorded", "market_price", price.id)
        return price

    @staticmethod
    def get_current_prices():
        return MarketPrice.objects.all().order_by("-observation_date")

    @staticmethod
    def get_prices_by_product(product_name):
        return MarketPrice.objects.filter(product_name=product_name).order_by("-observation_date")

    @staticmethod
    def get_prices_by_location(location):
        return MarketPrice.objects.filter(location=location).order_by("-observation_date")

    @staticmethod
    def compare_prices(product_name):
        prices = MarketPriceService.get_prices_by_product(product_name)
        if not prices:
            return {"product": product_name, "locations": {}, "average": None}
        by_location = {}
        for p in prices:
            by_location.setdefault(p.location, []).append(p.price_per_unit)
        averages = {loc: sum((v for v in vals), __import__("decimal").Decimal("0")) / len(vals) for loc, vals in by_location.items()}
        all_vals = [p.price_per_unit for p in prices]
        return {
            "product": product_name,
            "locations": {loc: [str(v) for v in vals] for loc, vals in by_location.items()},
            "average": sum(all_vals, __import__("decimal").Decimal("0")) / len(all_vals),
        }

    @staticmethod
    def calculate_average_price(product_name):
        prices = MarketPriceService.get_prices_by_product(product_name)
        if not prices:
            return None
        return sum((p.price_per_unit for p in prices), __import__("decimal").Decimal("0")) / len(prices)
