"""Accounts app tests."""
from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.services import AccountService


class AccountServiceTests(TestCase):
    def test_register_and_authenticate(self):
        user = AccountService.register(
            "alice", "alice@example.com", "pass123", "farmer",
            "+23277000000", "Alice Kamara", "Eastern",
        )
        self.assertIsNotNone(user.pk)
        self.assertEqual(user.username, "alice")
        self.assertEqual(user.role, "farmer")
        self.assertTrue(user.is_active)
        self.assertTrue(user.check_password("pass123"))
        self.assertFalse(user.check_password("wrong"))

    def test_authenticate_returns_none_for_wrong_password(self):
        AccountService.register(
            "carol", "carol@example.com", "secret", "administrator",
            "+23277000003", "Carol", "Northern",
        )
        self.assertIsNotNone(AccountService.authenticate("carol", "secret"))
        self.assertIsNone(AccountService.authenticate("carol", "wrong"))
        self.assertIsNone(AccountService.authenticate("nope", "secret"))

    def test_prevent_duplicate_username_and_email(self):
        AccountService.register(
            "bob", "bob@example.com", "pass", "buyer",
            "+23277000001", "Bob", "Western Area Urban",
        )
        with self.assertRaises(Exception):
            AccountService.register(
                "bob", "bob2@example.com", "pass", "buyer",
                "+23277000002", "Bob2", "Western Area Rural",
            )
        with self.assertRaises(Exception):
            AccountService.register(
                "bob2", "bob@example.com", "pass", "buyer",
                "+23277000002", "Bob2", "Western Area Rural",
            )

    def test_deactivate_account(self):
        user = AccountService.register(
            "dave", "dave@example.com", "pass", "transporter",
            "+23277000004", "Dave", "Southern",
        )
        admin = AccountService.register(
            "deactadmin", "deactadmin@example.com", "pass", "administrator",
            "+23277000005", "Admin", "Southern",
        )
        AccountService.deactivate_account(user.id, admin.id)
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertIsNone(AccountService.authenticate("dave", "pass"))


class AuthAPITests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = AccountService.register(
            "apitest", "apitest@example.com", "pass123", "buyer",
            "+23277000099", "API Tester", "Western Area Urban",
        )

    def test_register_api(self):
        resp = self.client.post("/api/auth/register/", {
            "username": "newuser", "email": "new@example.com",
            "password": "pass123", "role": "farmer",
            "phone": "+23277000098", "full_name": "New User", "district": "Eastern",
        }, format="json")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertIn("tokens", resp.data)
        self.assertIn("access", resp.data["tokens"])

    def test_public_registration_cannot_create_administrator(self):
        resp = self.client.post("/api/auth/register/", {
            "username": "publicadmin", "email": "publicadmin@example.com",
            "password": "pass123", "role": "administrator",
            "phone": "+23277000095", "full_name": "Public Admin", "district": "Eastern",
        }, format="json")
        self.assertEqual(resp.status_code, 400, resp.content)

    def test_profile_update_cannot_change_role(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = self.client.patch("/api/auth/profile/", {"role": "administrator"}, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, "buyer")

    def test_duplicate_registration_rejected(self):
        self.client.post("/api/auth/register/", {
            "username": "dup", "email": "dup@example.com", "password": "pass123",
            "role": "buyer", "phone": "+23277000097", "full_name": "Dup", "district": "Northern",
        }, format="json")
        resp = self.client.post("/api/auth/register/", {
            "username": "dup", "email": "dup2@example.com", "password": "pass123",
            "role": "buyer", "phone": "+23277000097", "full_name": "Dup2", "district": "Northern",
        }, format="json")
        self.assertEqual(resp.status_code, 400, resp.content)

    def test_login_api(self):
        resp = self.client.post("/api/auth/login/", {
            "username": "apitest", "password": "pass123",
        }, format="json")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertIn("access", resp.data["tokens"])

    def test_login_wrong_password(self):
        resp = self.client.post("/api/auth/login/", {
            "username": "apitest", "password": "wrong",
        }, format="json")
        self.assertEqual(resp.status_code, 401, resp.content)

    def test_profile_api_requires_auth(self):
        resp = self.client.get("/api/auth/profile/")
        self.assertEqual(resp.status_code, 401, resp.content)

    def test_profile_api_authenticated(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = self.client.get("/api/auth/profile/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["username"], "apitest")

    def test_admin_can_list_users(self):
        AccountService.register(
            "admin", "admin@example.com", "pass", "administrator",
            "+23277000096", "Admin", "Western Area Urban",
        )
        admin = get_user_model().objects.get(username="admin")
        refresh = RefreshToken.for_user(admin)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = self.client.get("/api/auth/users/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertGreaterEqual(len(resp.data), 2)

    def test_non_admin_cannot_list_users(self):
        refresh = RefreshToken.for_user(self.user)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
        resp = self.client.get("/api/auth/users/")
        self.assertEqual(resp.status_code, 403, resp.content)
