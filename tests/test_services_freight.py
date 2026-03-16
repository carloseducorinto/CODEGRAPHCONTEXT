"""Tests for FreightService."""

import pytest

from models.freight import FreightCreate
from repository.freight_repository import FreightRepository
from services.freight_service import FreightService


def test_create_freight_returns_freight_and_score() -> None:
    service = FreightService()
    data = FreightCreate(origin="SP", destination="RJ", weight_kg=10.0, value=500.0)
    freight, score = service.create_freight(data)
    assert freight.id
    assert freight.origin == "SP"
    assert freight.destination == "RJ"
    assert freight.weight_kg == 10.0
    assert 0 <= score <= 100


def test_get_freight_found() -> None:
    repo = FreightRepository()
    from models.freight import Freight
    f = Freight(id="f1", origin="A", destination="B", weight_kg=5, value=0)
    repo.save(f)
    service = FreightService(repository=repo)
    freight, score = service.get_freight("f1")
    assert freight is not None
    assert freight.id == "f1"
    assert score is not None


def test_get_freight_not_found() -> None:
    service = FreightService()
    freight, score = service.get_freight("nonexistent")
    assert freight is None
    assert score is None


def test_create_freight_persists_in_repo() -> None:
    repo = FreightRepository()
    service = FreightService(repository=repo)
    data = FreightCreate(origin="X", destination="Y", weight_kg=1.0, value=0)
    freight, _ = service.create_freight(data)
    assert repo.get_by_id(freight.id) == freight
