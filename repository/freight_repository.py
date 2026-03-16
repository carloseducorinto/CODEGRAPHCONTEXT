"""Repository layer - in-memory storage for Freight entities."""

from models.freight import Freight

from repository.store import FREIGHT_STORE


class FreightRepository:
    """In-memory repository for Freight. For demo only - no database."""

    def __init__(self, storage: dict | None = None) -> None:
        self._storage: dict = storage if storage is not None else FREIGHT_STORE

    def save(self, freight: Freight) -> Freight:
        """Persist freight and return it."""
        self._storage[freight.id] = freight
        return freight

    def get_by_id(self, freight_id: str) -> Freight | None:
        """Retrieve freight by id."""
        return self._storage.get(freight_id)
