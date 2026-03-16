"""Pricing utilities - used by Quote and Order services."""

from models.freight import Freight


def calculate_freight_cost(freight: Freight) -> float:
    """Base cost from weight and value. Used by quote and order."""
    base = freight.weight_kg * 2.5
    return base + (freight.value or 0) * 0.01


def apply_discount(amount: float, percent: float) -> float:
    """Apply discount percent. Used when building quotes."""
    return amount * (1 - percent / 100)
