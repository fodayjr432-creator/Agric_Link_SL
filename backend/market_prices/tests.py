"""Market prices app tests."""
from django.test import TestCase
from rest_framework.test import APIClient

from market_prices.services import MarketPriceService


class MarketPriceServiceTests(TestCase):
    def test_record_and_compare_prices(self):
        MarketPriceService.record_price("Rice", "Freetown", 5000.0, "2026-01-01")
        MarketPriceService.record_price("Rice", "Kenema", 5500.0, "2026-01-01")
        MarketPriceService.record_price("Rice", "Bo", 4800.0, "2026-01-02")

        prices = MarketPriceService.get_current_prices()
        self.assertEqual(len(prices), 3)

        comparison = MarketPriceService.compare_prices("Rice")
        self.assertIsNotNone(comparison["average"])
        self.assertIn("Freetown", comparison["locations"])

        avg = MarketPriceService.calculate_average_price("Rice")
        self.assertAlmostEqual(float(avg), 5100.0, places=2)

        self.assertIsNone(MarketPriceService.calculate_average_price("Nonexistent"))
