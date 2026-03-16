"""Tests for utils.validation."""

import pytest

from models.freight import Freight
from utils.validation import validate_freight_for_quote, validate_shipment


def test_validate_freight_for_quote_valid(sample_freight: Freight) -> None:
    assert validate_freight_for_quote(sample_freight) is True


def test_validate_freight_for_quote_none() -> None:
    assert validate_freight_for_quote(None) is False


def test_validate_freight_for_quote_zero_weight() -> None:
    freight = Freight(id="x", origin="A", destination="B", weight_kg=0, value=0)
    assert validate_freight_for_quote(freight) is False


def test_validate_shipment_valid() -> None:
    assert validate_shipment("f-1", "q-1") is True


def test_validate_shipment_empty_freight_id() -> None:
    assert validate_shipment("", "q-1") is False


def test_validate_shipment_empty_quote_id() -> None:
    assert validate_shipment("f-1", "") is False
