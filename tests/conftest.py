"""Shared fixtures for tests."""

import pytest

from models.freight import Freight, FreightCreate
from repository.store import (
    FREIGHT_STORE,
    QUOTE_STORE,
    SHIPMENT_STORE,
    ORDER_STORE,
)


@pytest.fixture(autouse=True)
def clear_shared_stores() -> None:
    """Clear shared in-memory stores before each test for isolation."""
    FREIGHT_STORE.clear()
    QUOTE_STORE.clear()
    SHIPMENT_STORE.clear()
    ORDER_STORE.clear()

from models.quote import Quote, QuoteCreate
from models.shipment import Shipment, ShipmentCreate
from models.order import Order, OrderCreate


@pytest.fixture
def sample_freight() -> Freight:
    return Freight(
        id="f-001",
        origin="SP",
        destination="RJ",
        weight_kg=10.0,
        value=500.0,
    )


@pytest.fixture
def sample_freight_create() -> FreightCreate:
    return FreightCreate(origin="SP", destination="RJ", weight_kg=10.0, value=500.0)


@pytest.fixture
def sample_quote() -> Quote:
    return Quote(
        id="q-001",
        freight_id="f-001",
        amount=25.50,
        valid_until_days=7,
    )


@pytest.fixture
def sample_quote_create() -> QuoteCreate:
    return QuoteCreate(freight_id="f-001", valid_days=7)


@pytest.fixture
def sample_shipment() -> Shipment:
    return Shipment(
        id="s-001",
        freight_id="f-001",
        quote_id="q-001",
        carrier="Correios",
        status="pending",
    )


@pytest.fixture
def sample_shipment_create() -> ShipmentCreate:
    return ShipmentCreate(freight_id="f-001", quote_id="q-001", carrier="Correios")


@pytest.fixture
def sample_order() -> Order:
    return Order(
        id="o-001",
        freight_id="f-001",
        quote_id="q-001",
        customer_id="C001",
        total_amount=25.50,
    )


@pytest.fixture
def sample_order_create() -> OrderCreate:
    return OrderCreate(freight_id="f-001", quote_id="q-001", customer_id="C001")
