"""Tests for QuoteService."""

import pytest

from models.freight import Freight
from models.quote import QuoteCreate
from repository.freight_repository import FreightRepository
from repository.quote_repository import QuoteRepository
from services.freight_service import FreightService
from services.quote_service import QuoteService


def test_create_quote_success(sample_freight: Freight) -> None:
    freight_repo = FreightRepository()
    freight_repo.save(sample_freight)
    freight_svc = FreightService(repository=freight_repo)
    quote_repo = QuoteRepository()
    service = QuoteService(freight_service=freight_svc, repository=quote_repo)
    data = QuoteCreate(freight_id=sample_freight.id, valid_days=7)
    quote = service.create_quote(data)
    assert quote is not None
    assert quote.freight_id == sample_freight.id
    assert quote.amount > 0
    assert quote.valid_until_days == 7


def test_create_quote_freight_not_found() -> None:
    service = QuoteService()
    data = QuoteCreate(freight_id="nonexistent", valid_days=7)
    assert service.create_quote(data) is None


def test_create_quote_invalid_freight_zero_weight() -> None:
    freight_repo = FreightRepository()
    from models.freight import Freight
    f = Freight(id="f0", origin="A", destination="B", weight_kg=0, value=0)
    freight_repo.save(f)
    freight_svc = FreightService(repository=freight_repo)
    service = QuoteService(freight_service=freight_svc)
    data = QuoteCreate(freight_id="f0", valid_days=7)
    assert service.create_quote(data) is None


def test_get_quote_found(sample_quote) -> None:
    quote_repo = QuoteRepository()
    quote_repo.save(sample_quote)
    service = QuoteService(repository=quote_repo)
    assert service.get_quote(sample_quote.id) == sample_quote


def test_get_quote_not_found() -> None:
    service = QuoteService()
    assert service.get_quote("nonexistent") is None
