"""User and role management domain models."""

from typing import Optional
from .base import BaseEntity


class User(BaseEntity):
    """Central user account supporting role-based access control."""

    def __init__(
        self,
        id: str,
        username: str,
        email: str,
        password_hash: str,
        role: str,
        phone: str,
        full_name: str,
        district: str,
        is_active: bool = True,
    ):
        super().__init__(id)
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.phone = phone
        self.full_name = full_name
        self.district = district
        self.is_active = is_active
        self.profile = None

    def deactivate(self):
        self.is_active = False
        self.touch()

    def activate(self):
        self.is_active = True
        self.touch()

    def has_role(self, role: str) -> bool:
        return self.role == role

    def is_admin(self) -> bool:
        return self.role == "administrator"

    def is_farmer(self) -> bool:
        return self.role == "farmer"

    def is_buyer(self) -> bool:
        return self.role == "buyer"

    def is_transporter(self) -> bool:
        return self.role == "transporter"


class FarmerProfile(BaseEntity):
    """Extended profile for a farmer user."""

    def __init__(
        self,
        id: str,
        user_id: str,
        farm_location: str,
        farm_size_hectares: Optional[float] = None,
        community: Optional[str] = None,
    ):
        super().__init__(id)
        self.user_id = user_id
        self.farm_location = farm_location
        self.farm_size_hectares = farm_size_hectares
        self.community = community


class BuyerProfile(BaseEntity):
    """Extended profile for a buyer user."""

    def __init__(
        self,
        id: str,
        user_id: str,
        buyer_type: str = "individual",
        business_name: Optional[str] = None,
    ):
        super().__init__(id)
        self.user_id = user_id
        self.buyer_type = buyer_type
        self.business_name = business_name


class TransporterProfile(BaseEntity):
    """Extended profile for a transporter user."""

    def __init__(
        self,
        id: str,
        user_id: str,
        vehicle_type: str,
        vehicle_capacity_kg: float,
        operating_locations: str = "",
        availability_status: str = "available",
    ):
        super().__init__(id)
        self.user_id = user_id
        self.vehicle_type = vehicle_type
        self.vehicle_capacity_kg = vehicle_capacity_kg
        self.operating_locations = operating_locations
        self.availability_status = availability_status
