"""Tests for OrderRepository."""

import pytest

from models.order import Order
from repository.order_repository import OrderRepository


def test_save_and_get_by_id(sample_order: Order) -> None:
    repo = OrderRepository()
    saved = repo.save(sample_order)
    assert saved == sample_order
    assert repo.get_by_id(sample_order.id) == sample_order


def test_get_by_id_not_found() -> None:
    repo = OrderRepository()
    assert repo.get_by_id("nonexistent") is None
