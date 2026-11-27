"""Shared business constants mirroring the AgriLink SL prototype rules.

These values preserve the terminal prototype's business rules exactly so the
Django backend behaves identically to the tested prototype.
"""

CURRENCY = "SLE"
COUNTRY = "Sierra Leone"

USER_ROLES = ["farmer", "buyer", "transporter", "administrator"]

PRODUCT_CATEGORIES = [
    "Grains",
    "Tubers",
    "Vegetables",
    "Fruits",
    "Legumes",
    "Livestock",
    "Poultry",
    "Fish",
    "Oil Palm",
    "Cocoa",
    "Coffee",
    "Other",
]

MEASUREMENT_UNITS = ["bags", "kilograms", "tonnes", "crates"]

DISTRICTS = [
    "Western Area Urban",
    "Western Area Rural",
    "Eastern",
    "Northern",
    "North Western",
    "Southern",
]

ORDER_STATUSES = [
    "Pending",
    "Accepted",
    "Rejected",
    "Payment Pending",
    "Paid",
    "Processing",
    "Ready for Collection",
    "In Transit",
    "Delivered",
    "Completed",
    "Cancelled",
    "Disputed",
]

PAYMENT_STATUSES = ["Pending", "Successful", "Failed", "Refunded", "Disputed"]

DELIVERY_STATUSES = [
    "Pending Assignment",
    "Assigned",
    "Pickup Scheduled",
    "Collected",
    "In Transit",
    "Delivered",
    "Failed",
    "Cancelled",
]

VALID_ORDER_TRANSITIONS = {
    "Pending": ["Accepted", "Cancelled", "Disputed"],
    "Accepted": ["Payment Pending", "Cancelled", "Disputed"],
    "Payment Pending": ["Paid", "Failed", "Cancelled", "Disputed"],
    "Paid": ["Processing", "Cancelled", "Disputed"],
    "Processing": ["Ready for Collection", "Cancelled", "Disputed"],
    "Ready for Collection": ["In Transit", "Cancelled", "Disputed"],
    "In Transit": ["Delivered", "Failed", "Disputed"],
    "Delivered": ["Completed", "Disputed"],
    "Completed": [],
    "Cancelled": [],
    "Rejected": [],
    "Disputed": [],
}

VALID_DELIVERY_TRANSITIONS = {
    "Pending Assignment": ["Assigned", "Cancelled"],
    "Assigned": ["Pickup Scheduled", "Cancelled", "Failed"],
    "Pickup Scheduled": ["Collected", "Cancelled", "Failed"],
    "Collected": ["In Transit", "Failed"],
    "In Transit": ["Delivered", "Failed"],
    "Delivered": [],
    "Failed": [],
    "Cancelled": [],
}

VALID_PAYMENT_TRANSITIONS = {
    "Pending": ["Successful", "Failed"],
    "Successful": ["Held", "Refunded", "Disputed"],
    "Held": ["Released", "Refunded", "Disputed"],
    "Released": [],
    "Failed": [],
    "Refunded": [],
    "Disputed": [],
}

PAYMENT_STATUSES_WITH_ESCROW = [
    "Pending",
    "Successful",
    "Held",
    "Released",
    "Failed",
    "Refunded",
    "Disputed",
]

BUYER_TYPES = ["individual", "business"]
TRANSPORTER_AVAILABILITY = ["available", "unavailable", "busy"]

ESCROW_RELEASE_REQUIRED_MESSAGE = (
    "Escrow release requires delivery confirmation"
)
