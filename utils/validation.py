"""Validation utilities - used by Shipment and Order services."""

from models.freight import Freight


def validate_freight_for_quote(freight: Freight | None) -> bool:
    """Check if freight exists and can receive a quote."""
    return freight is not None and freight.weight_kg > 0


def validate_shipment(freight_id: str, quote_id: str) -> bool:
    """Validate shipment can be created for given freight and quote."""
    return bool(freight_id and quote_id)
