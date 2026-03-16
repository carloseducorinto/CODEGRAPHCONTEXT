"""Tests for QuoteRepository."""

import pytest

from models.quote import Quote
from repository.quote_repository import QuoteRepository


def test_save_and_get_by_id(sample_quote: Quote) -> None:
    repo = QuoteRepository()
    saved = repo.save(sample_quote)
    assert saved == sample_quote
    assert repo.get_by_id(sample_quote.id) == sample_quote


def test_get_by_id_not_found() -> None:
    repo = QuoteRepository()
    assert repo.get_by_id("nonexistent") is None
