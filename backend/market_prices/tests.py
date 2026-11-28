"""Market prices app tests."""
from datetime import datetime, timezone

from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from market_prices.services import MarketPriceService
from accounts.services import AccountService


class MarketPriceServiceTests(TestCase):
    def setUp(self):
        self.farmer = AccountService.register(
            "pricefarmer", "pricefarmer@example.com", "pass", "farmer",
            "+23277002001", "Price Farmer", "Eastern",
        )

    def test_record_and_compare_prices(self):
        actor_id = self.farmer.id
        jan1 = datetime(2026, 1, 1, tzinfo=timezone.utc)
        jan2 = datetime(2026, 1, 2, tzinfo=timezone.utc)
        MarketPriceService.record_price("Rice", "Freetown", 5000.0, actor_id, jan1)
        MarketPriceService.record_price("Rice", "Kenema", 5500.0, actor_id, jan1)
        MarketPriceService.record_price("Rice", "Bo", 4800.0, actor_id, jan2)

        prices = MarketPriceService.get_current_prices()
        self.assertEqual(len(prices), 3)

        comparison = MarketPriceService.compare_prices("Rice")
        self.assertIsNotNone(comparison["average"])
        self.assertIn("Freetown", comparison["locations"])

        avg = MarketPriceService.calculate_average_price("Rice")
        self.assertAlmostEqual(float(avg), 5100.0, places=2)

        self.assertIsNone(MarketPriceService.calculate_average_price("Nonexistent"))

    def test_record_price_api_requires_farmer_or_admin(self):
        client = APIClient()
        data = {"product_name": "Rice", "location": "Kenema", "price_per_unit": 5000}
        self.assertEqual(client.post("/api/market-prices/", data, format="json").status_code, 401)

        buyer = AccountService.register(
            "pricebuyer", "pricebuyer@example.com", "pass", "buyer",
            "+23277002002", "Price Buyer", "Eastern",
        )
        buyer_token = RefreshToken.for_user(buyer)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {buyer_token.access_token}")
        self.assertEqual(client.post("/api/market-prices/", data, format="json").status_code, 403)

        farmer_token = RefreshToken.for_user(self.farmer)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {farmer_token.access_token}")
        response = client.post("/api/market-prices/", data, format="json")
        self.assertEqual(response.status_code, 201, response.content)
