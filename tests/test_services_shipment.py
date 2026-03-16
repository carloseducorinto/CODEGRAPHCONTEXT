"""Tests for ShipmentService."""

import pytest

from models.freight import Freight
from models.quote import Quote
from models.shipment import ShipmentCreate
from repository.freight_repository import FreightRepository
from repository.quote_repository import QuoteRepository
from repository.shipment_repository import ShipmentRepository
from services.freight_service import FreightService
from services.quote_service import QuoteService
from services.shipment_service import ShipmentService


def test_create_shipment_success(sample_freight: Freight, sample_quote: Quote) -> None:
    freight_repo = FreightRepository()
    freight_repo.save(sample_freight)
    quote_repo = QuoteRepository()
    quote_repo.save(sample_quote)
    freight_svc = FreightService(repository=freight_repo)
    quote_svc = QuoteService(freight_service=freight_svc, repository=quote_repo)
    ship_repo = ShipmentRepository()
    service = ShipmentService(
        freight_service=freight_svc,
        quote_service=quote_svc,
        repository=ship_repo,
    )
    data = ShipmentCreate(
        freight_id=sample_freight.id,
        quote_id=sample_quote.id,
        carrier="Correios",
    )
    shipment = service.create_shipment(data)
    assert shipment is not None
    assert shipment.freight_id == sample_freight.id
    assert shipment.quote_id == sample_quote.id
    assert shipment.carrier == "Correios"
    assert shipment.status == "pending"


def test_create_shipment_invalid_validation() -> None:
    service = ShipmentService()
    data = ShipmentCreate(freight_id="", quote_id="q1", carrier="C")
    assert service.create_shipment(data) is None


def test_create_shipment_freight_not_found(sample_quote: Quote) -> None:
    quote_repo = QuoteRepository()
    quote_repo.save(sample_quote)
    quote_svc = QuoteService(repository=quote_repo)
    service = ShipmentService(quote_service=quote_svc)
    data = ShipmentCreate(
        freight_id="nonexistent",
        quote_id=sample_quote.id,
        carrier="C",
    )
    assert service.create_shipment(data) is None


def test_get_shipment_found(sample_shipment) -> None:
    repo = ShipmentRepository()
    repo.save(sample_shipment)
    service = ShipmentService(repository=repo)
    assert service.get_shipment(sample_shipment.id) == sample_shipment


def test_get_shipment_not_found() -> None:
    service = ShipmentService()
    assert service.get_shipment("nonexistent") is None


def test_get_shipment_with_freight(sample_freight: Freight, sample_shipment) -> None:
    freight_repo = FreightRepository()
    freight_repo.save(sample_freight)
    ship_repo = ShipmentRepository()
    ship_repo.save(sample_shipment)
    freight_svc = FreightService(repository=freight_repo)
    service = ShipmentService(freight_service=freight_svc, repository=ship_repo)
    result = service.get_shipment_with_freight(sample_shipment.id)
    assert result is not None
    assert "shipment" in result
    assert "freight" in result
    assert "freight_score" in result
    assert result["freight"]["id"] == sample_freight.id


def test_get_shipment_with_freight_not_found() -> None:
    service = ShipmentService()
    assert service.get_shipment_with_freight("nonexistent") is None
