"""Tests for ShipmentRepository."""

import pytest

from models.shipment import Shipment
from repository.shipment_repository import ShipmentRepository


def test_save_and_get_by_id(sample_shipment: Shipment) -> None:
    repo = ShipmentRepository()
    saved = repo.save(sample_shipment)
    assert saved == sample_shipment
    assert repo.get_by_id(sample_shipment.id) == sample_shipment


def test_get_by_id_not_found() -> None:
    repo = ShipmentRepository()
    assert repo.get_by_id("nonexistent") is None
