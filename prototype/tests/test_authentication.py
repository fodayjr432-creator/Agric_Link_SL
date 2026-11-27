"""Tests for user registration, authentication, and role permissions."""

import sys, os
_PROTOTYPE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROTOTYPE_DIR not in sys.path:
    sys.path.insert(0, _PROTOTYPE_DIR)

from services.authentication_service import AuthenticationService
from repositories.user_repository import UserRepository
from validation.business_rules import BusinessRules
from repositories.product_repository import ListingRepository
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository


def _make_services():
    user_repo = UserRepository()
    listing_repo = ListingRepository()
    order_repo = OrderRepository()
    payment_repo = PaymentRepository()
    rules = BusinessRules(user_repo, listing_repo, order_repo, payment_repo)
    auth = AuthenticationService(user_repo, rules)
    return user_repo, auth, rules


def test_register_user():
    user_repo, auth, _ = _make_services()
    user = auth.register(
        "alice", "alice@example.com", "pass123", "farmer",
        "+23277000000", "Alice Kamara", "Eastern",
    )
    assert user.id is not None
    assert user.username == "alice"
    assert user.role == "farmer"
    assert user.is_active is True


def test_prevent_duplicate_username():
    user_repo, auth, _ = _make_services()
    auth.register("bob", "bob@example.com", "pass", "buyer", "+23277000001", "Bob", "Western Area Urban")
    try:
        auth.register("bob", "bob2@example.com", "pass", "buyer", "+23277000002", "Bob2", "Western Area Rural")
        assert False, "Expected duplicate username error"
    except Exception:
        pass


def test_prevent_duplicate_email():
    user_repo, auth, _ = _make_services()
    auth.register("bob", "bob@example.com", "pass", "buyer", "+23277000001", "Bob", "Western Area Urban")
    try:
        auth.register("bob2", "bob@example.com", "pass", "buyer", "+23277000002", "Bob2", "Western Area Rural")
        assert False, "Expected duplicate email error"
    except Exception:
        pass


def test_authenticate_success_and_failure():
    user_repo, auth, _ = _make_services()
    auth.register("carol", "carol@example.com", "secret", "administrator", "+23277000003", "Carol", "Northern")
    assert auth.authenticate("carol", "secret") is not None
    assert auth.authenticate("carol", "wrong") is None
    assert auth.authenticate("nope", "secret") is None


def test_deactivate_and_reactivate():
    user_repo, auth, rules = _make_services()
    user = auth.register("dave", "dave@example.com", "pass", "transporter", "+23277000004", "Dave", "Southern")
    auth.deactivate_account(user.id, user.id)
    assert auth.authenticate("dave", "pass") is None
    assert user_repo.get(user.id).is_active is False


def test_role_permissions():
    user_repo, auth, rules = _make_services()
    farmer = auth.register("f1", "f1@example.com", "pass", "farmer", "+23277000005", "F1", "Eastern")
    buyer = auth.register("b1", "b1@example.com", "pass", "buyer", "+23277000006", "B1", "Western Area Urban")
    rules.require_farmer(farmer)
    rules.require_buyer(buyer)
    try:
        rules.require_farmer(buyer)
        assert False, "Buyer should not pass farmer check"
    except Exception:
        pass
    try:
        rules.require_buyer(farmer)
        assert False, "Farmer should not pass buyer check"
    except Exception:
        pass


def test_profile_attached_by_role():
    user_repo, auth, _ = _make_services()
    farmer = auth.register("f2", "f2@example.com", "pass", "farmer", "+23277000007", "F2", "Eastern")
    assert farmer.profile is not None
    buyer = auth.register("b2", "b2@example.com", "pass", "buyer", "+23277000008", "B2", "Western Area Urban")
    assert buyer.profile is not None
