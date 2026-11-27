"""Shared exceptions for the backend business-logic layer."""


class BusinessRuleError(ValueError):
    """Raised when a mandatory business rule is violated."""
