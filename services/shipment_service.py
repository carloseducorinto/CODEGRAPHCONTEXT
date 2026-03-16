"""Shipment service - depends on FreightService, QuoteService, validation."""

import uuid

from models.shipment import Shipment, ShipmentCreate
from repository.shipment_repository import ShipmentRepository
from services.freight_service import FreightService
from services.quote_service import QuoteService
from utils.validation import validate_shipment


class ShipmentService:
    def __init__(
        self,
        freight_service: FreightService | None = None,
        quote_service: QuoteService | None = None,
        repository: ShipmentRepository | None = None,
    ) -> None:
        self.freight_service = freight_service or FreightService()
        self.quote_service = quote_service or QuoteService()
        self.repository = repository or ShipmentRepository()

    def create_shipment(self, data: ShipmentCreate) -> Shipment | None:
        """Uses FreightService, QuoteService, validation."""
        if not validate_shipment(data.freight_id, data.quote_id):
            return None
        freight, _ = self.freight_service.get_freight(data.freight_id)
        quote = self.quote_service.get_quote(data.quote_id)
        if freight is None or quote is None:
            return None
        shipment = Shipment(
            id=str(uuid.uuid4()),
            freight_id=data.freight_id,
            quote_id=data.quote_id,
            carrier=data.carrier,
            status="pending",
        )
        return self.repository.save(shipment)

    def get_shipment(self, shipment_id: str) -> Shipment | None:
        return self.repository.get_by_id(shipment_id)

    def get_shipment_with_freight(self, shipment_id: str) -> dict | None:
        """Enriches shipment with freight data via FreightService."""
        shipment = self.repository.get_by_id(shipment_id)
        if shipment is None:
            return None
        freight, score = self.freight_service.get_freight(shipment.freight_id)
        return {
            "shipment": shipment.model_dump(),
            "freight": freight.model_dump() if freight else None,
            "freight_score": score,
        }
