"""Tests for Pydantic models validation."""

import pytest

from models.freight import Freight, FreightCreate
from models.quote import Quote, QuoteCreate
from models.order import OrderCreate
from models.shipment import ShipmentCreate


def test_freight_create_valid() -> None:
    data = FreightCreate(origin="SP", destination="RJ", weight_kg=10.0, value=0)
    assert data.origin == "SP"
    assert data.weight_kg == 10.0


def test_freight_create_invalid_weight() -> None:
    with pytest.raises(ValueError):
        FreightCreate(origin="A", destination="B", weight_kg=0, value=0)


def test_quote_create_valid() -> None:
    data = QuoteCreate(freight_id="f1", valid_days=14)
    assert data.freight_id == "f1"
    assert data.valid_days == 14


def test_shipment_create_valid() -> None:
    data = ShipmentCreate(freight_id="f1", quote_id="q1", carrier="Correios")
    assert data.carrier == "Correios"


def test_order_create_valid() -> None:
    data = OrderCreate(freight_id="f1", quote_id="q1", customer_id="C001")
    assert data.customer_id == "C001"
