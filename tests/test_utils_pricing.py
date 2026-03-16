"""Tests for utils.pricing."""

import pytest

from models.freight import Freight
from utils.pricing import apply_discount, calculate_freight_cost


def test_calculate_freight_cost(sample_freight: Freight) -> None:
    cost = calculate_freight_cost(sample_freight)
    assert cost == 10.0 * 2.5 + 500 * 0.01
    assert cost == 30.0


def test_calculate_freight_cost_zero_value() -> None:
    freight = Freight(id="x", origin="A", destination="B", weight_kg=10, value=0)
    cost = calculate_freight_cost(freight)
    assert cost == 25.0


def test_apply_discount() -> None:
    assert apply_discount(100.0, 10) == 90.0
    assert apply_discount(100.0, 0) == 100.0
    assert apply_discount(100.0, 100) == 0.0
