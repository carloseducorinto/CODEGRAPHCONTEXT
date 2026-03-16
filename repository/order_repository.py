"""Repository for Order entities."""

from models.order import Order

from repository.store import ORDER_STORE


class OrderRepository:
    def __init__(self, storage: dict | None = None) -> None:
        self._storage: dict = storage if storage is not None else ORDER_STORE

    def save(self, order: Order) -> Order:
        self._storage[order.id] = order
        return order

    def get_by_id(self, order_id: str) -> Order | None:
        return self._storage.get(order_id)
