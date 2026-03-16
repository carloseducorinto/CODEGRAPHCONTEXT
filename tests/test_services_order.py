"""Tests for OrderService."""

import pytest

from models.freight import Freight
from models.order import OrderCreate
from models.quote import Quote
from repository.freight_repository import FreightRepository
from repository.order_repository import OrderRepository
from repository.quote_repository import QuoteRepository
from services.freight_service import FreightService
from services.order_service import OrderService
from services.quote_service import QuoteService


def test_create_order_success(
    sample_freight: Freight, sample_quote: Quote
) -> None:
    freight_repo = FreightRepository()
    freight_repo.save(sample_freight)
    quote_repo = QuoteRepository()
    quote_repo.save(sample_quote)
    freight_svc = FreightService(repository=freight_repo)
    quote_svc = QuoteService(freight_service=freight_svc, repository=quote_repo)
    order_repo = OrderRepository()
    service = OrderService(
        freight_service=freight_svc,
        quote_service=quote_svc,
        repository=order_repo,
    )
    data = OrderCreate(
        freight_id=sample_freight.id,
        quote_id=sample_quote.id,
        customer_id="C001",
    )
    order = service.create_order(data)
    assert order is not None
    assert order.freight_id == sample_freight.id
    assert order.quote_id == sample_quote.id
    assert order.total_amount == sample_quote.amount


def test_create_order_freight_not_found(sample_quote: Quote) -> None:
    quote_repo = QuoteRepository()
    quote_repo.save(sample_quote)
    quote_svc = QuoteService(repository=quote_repo)
    service = OrderService(quote_service=quote_svc)
    data = OrderCreate(
        freight_id="nonexistent",
        quote_id=sample_quote.id,
        customer_id="C001",
    )
    assert service.create_order(data) is None


def test_create_order_quote_not_found(sample_freight: Freight) -> None:
    freight_repo = FreightRepository()
    freight_repo.save(sample_freight)
    freight_svc = FreightService(repository=freight_repo)
    service = OrderService(freight_service=freight_svc)
    data = OrderCreate(
        freight_id=sample_freight.id,
        quote_id="nonexistent",
        customer_id="C001",
    )
    assert service.create_order(data) is None


def test_get_order_found(sample_order) -> None:
    repo = OrderRepository()
    repo.save(sample_order)
    service = OrderService(repository=repo)
    assert service.get_order(sample_order.id) == sample_order


def test_get_order_not_found() -> None:
    service = OrderService()
    assert service.get_order("nonexistent") is None


def test_get_order_full_details(
    sample_freight: Freight, sample_quote: Quote, sample_order
) -> None:
    freight_repo = FreightRepository()
    freight_repo.save(sample_freight)
    quote_repo = QuoteRepository()
    quote_repo.save(sample_quote)
    order_repo = OrderRepository()
    order_repo.save(sample_order)
    freight_svc = FreightService(repository=freight_repo)
    quote_svc = QuoteService(freight_service=freight_svc, repository=quote_repo)
    service = OrderService(
        freight_service=freight_svc,
        quote_service=quote_svc,
        repository=order_repo,
    )
    result = service.get_order_full_details(sample_order.id)
    assert result is not None
    assert "order" in result
    assert "freight" in result
    assert "quote" in result
    assert "total_formatted" in result
    assert "cost_estimate" in result
    assert result["order"]["id"] == sample_order.id


def test_get_order_full_details_not_found() -> None:
    service = OrderService()
    assert service.get_order_full_details("nonexistent") is None
