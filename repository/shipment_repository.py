"""Repository for Shipment entities."""

from models.shipment import Shipment

from repository.store import SHIPMENT_STORE


class ShipmentRepository:
    def __init__(self, storage: dict | None = None) -> None:
        self._storage: dict = storage if storage is not None else SHIPMENT_STORE

    def save(self, shipment: Shipment) -> Shipment:
        self._storage[shipment.id] = shipment
        return shipment

    def get_by_id(self, shipment_id: str) -> Shipment | None:
        return self._storage.get(shipment_id)
