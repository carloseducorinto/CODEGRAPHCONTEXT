"""Scoring utilities for freight."""

from models.freight import Freight


def normalize_score(raw: float) -> float:
    """Clamp score to 0-100. Not used anywhere."""
    return max(0.0, min(100.0, raw))


def calculate_score(freight: Freight) -> float:
    """
    Calculate a score for the freight (0-100).
    Simple logic based on weight_kg and value for demo purposes.
    """
    base = min(100.0, freight.weight_kg * 2) if freight.weight_kg else 0.0
    value_bonus = min(20.0, (freight.value or 0) / 500) if freight.value else 0.0
    return min(100.0, base + value_bonus)
