"""Repository for Quote entities."""

from models.quote import Quote

from repository.store import QUOTE_STORE


class QuoteRepository:
    def __init__(self, storage: dict | None = None) -> None:
        self._storage: dict = storage if storage is not None else QUOTE_STORE

    def save(self, quote: Quote) -> Quote:
        self._storage[quote.id] = quote
        return quote

    def get_by_id(self, quote_id: str) -> Quote | None:
        return self._storage.get(quote_id)
