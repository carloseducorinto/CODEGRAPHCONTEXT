"""Tests for FreightRepository."""

import pytest

from models.freight import Freight
from repository.freight_repository import FreightRepository


def test_save_and_get_by_id(sample_freight: Freight) -> None:
    repo = FreightRepository()
    saved = repo.save(sample_freight)
    assert saved == sample_freight
    assert repo.get_by_id(sample_freight.id) == sample_freight


def test_get_by_id_not_found() -> None:
    repo = FreightRepository()
    assert repo.get_by_id("nonexistent") is None


def test_save_overwrites() -> None:
    repo = FreightRepository()
    f1 = Freight(id="same", origin="A", destination="B", weight_kg=1, value=0)
    f2 = Freight(id="same", origin="X", destination="Y", weight_kg=2, value=1)
    repo.save(f1)
    repo.save(f2)
    assert repo.get_by_id("same").origin == "X"
