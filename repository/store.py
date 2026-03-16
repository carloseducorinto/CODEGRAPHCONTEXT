"""Shared in-memory storage for demo - all repository instances use these."""

# Module-level dicts so all Repository instances share the same data
FREIGHT_STORE: dict = {}
QUOTE_STORE: dict = {}
SHIPMENT_STORE: dict = {}
ORDER_STORE: dict = {}
