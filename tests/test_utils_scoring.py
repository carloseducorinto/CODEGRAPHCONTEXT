"""Tests for utils.scoring."""

import pytest

from models.freight import Freight
from utils.scoring import calculate_score


def test_calculate_score_with_weight_and_value(sample_freight: Freight) -> None:
    score = calculate_score(sample_freight)
    assert 0 <= score <= 100
    assert score > 0


def test_calculate_score_zero_weight() -> None:
    freight = Freight(id="x", origin="A", destination="B", weight_kg=0, value=100)
    score = calculate_score(freight)
    assert score <= 100


def test_calculate_score_zero_value(sample_freight: Freight) -> None:
    sample_freight.value = 0
    score = calculate_score(sample_freight)
    assert score >= 0


def test_calculate_score_caps_at_100() -> None:
    freight = Freight(
        id="x", origin="A", destination="B", weight_kg=100, value=10000
    )
    score = calculate_score(freight)
    assert score == 100.0
