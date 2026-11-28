"""Notifications app tests."""
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService
from notifications.services import NotificationService


class NotificationServiceTests(TestCase):
    def setUp(self):
        self.user = AccountService.register(
            "nuser", "nuser@example.com", "pass", "buyer",
            "+23277000095", "Notification User", "Western Area Urban",
        )

    def test_notify_and_mark_read(self):
        notif = NotificationService.notify(
            self.user.id, "Welcome to AgriLink SL", "info"
        )
        self.assertFalse(notif.is_read)

        got = NotificationService.get_notifications_for_user(self.user.id)
        self.assertEqual(len(got), 1)

        marked = NotificationService.mark_read(notif.id, self.user.id)
        marked.refresh_from_db()
        self.assertTrue(marked.is_read)

    def test_log_activity(self):
        log = NotificationService.log_activity(
            self.user.id, "order_created", "order", "ord_123"
        )
        self.assertEqual(log.action, "order_created")
        self.assertEqual(log.entity_type, "order")

    def test_mark_read_wrong_user(self):
        other = AccountService.register(
            "nuser2", "nuser2@example.com", "pass", "buyer",
            "+23277000094", "Other User", "Eastern",
        )
        notif = NotificationService.notify(self.user.id, "msg", "info")
        from core.exceptions import BusinessRuleError
        with self.assertRaises(BusinessRuleError):
            NotificationService.mark_read(notif.id, other.id)


class NotificationAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = AccountService.register(
            "napi", "napi@example.com", "pass", "buyer",
            "+23277000096", "Notification API", "Western Area Urban",
        )
        self.refresh = RefreshToken.for_user(self.user)
        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {self.refresh.access_token}"
        )
        NotificationService.notify(self.user.id, "Test notification", "info")

    def test_my_notifications_api(self):
        resp = self.client.get("/api/notifications/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 1)

    def test_mark_read_api(self):
        notif_id = resp = self.client.get("/api/notifications/").data[0]["id"]
        resp = self.client.patch(f"/api/notifications/{notif_id}/read/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertTrue(resp.data["is_read"])

    def test_only_administrator_can_send_notification(self):
        payload = {
            "user_id": str(self.user.id),
            "message": "Authorized message",
            "notification_type": "info",
        }
        response = self.client.post("/api/notifications/send/", payload, format="json")
        self.assertEqual(response.status_code, 403, response.content)

        admin = AccountService.register(
            "notifyadmin", "notifyadmin@example.com", "pass", "administrator",
            "+23277002003", "Notification Admin", "Western Area Urban",
        )
        admin_token = RefreshToken.for_user(admin)
        admin_client = APIClient()
        admin_client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_token.access_token}")
        response = admin_client.post("/api/notifications/send/", payload, format="json")
        self.assertEqual(response.status_code, 201, response.content)
