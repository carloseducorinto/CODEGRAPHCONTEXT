"""Order service - aggregates FreightService, QuoteService, ShipmentService."""

import uuid

from models.order import Order, OrderCreate
from repository.order_repository import OrderRepository
from services.freight_service import FreightService
from services.quote_service import QuoteService
from services.shipment_service import ShipmentService
from utils.formatters import format_currency
from utils.pricing import calculate_freight_cost
from utils.scoring import calculate_score


class OrderService:
    def __init__(
        self,
        freight_service: FreightService | None = None,
        quote_service: QuoteService | None = None,
        shipment_service: ShipmentService | None = None,
        repository: OrderRepository | None = None,
    ) -> None:
        self.freight_service = freight_service or FreightService()
        self.quote_service = quote_service or QuoteService()
        self.shipment_service = shipment_service or ShipmentService()
        self.repository = repository or OrderRepository()

    def create_order(self, data: OrderCreate) -> Order | None:
        """Uses FreightService, QuoteService; computes total from quote."""
        freight, _ = self.freight_service.get_freight(data.freight_id)
        quote = self.quote_service.get_quote(data.quote_id)
        if freight is None or quote is None:
            return None
        total = quote.amount
        order = Order(
            id=str(uuid.uuid4()),
            freight_id=data.freight_id,
            quote_id=data.quote_id,
            customer_id=data.customer_id,
            total_amount=total,
        )
        return self.repository.save(order)

    def get_order(self, order_id: str) -> Order | None:
        return self.repository.get_by_id(order_id)

    def get_order_full_details(self, order_id: str) -> dict | None:
        """Aggregates Order + Freight (with score) + Quote via all three services."""
        order = self.repository.get_by_id(order_id)
        if order is None:
            return None
        freight, score = self.freight_service.get_freight(order.freight_id)
        quote = self.quote_service.get_quote(order.quote_id)
        cost_estimate = calculate_freight_cost(freight) if freight else 0.0
        freight_score = calculate_score(freight) if freight else None
        total_formatted = format_currency(order.total_amount)
        return {
            "order": order.model_dump(),
            "total_formatted": total_formatted,
            "freight": freight.model_dump() if freight else None,
            "freight_score": freight_score,
            "quote": quote.model_dump() if quote else None,
            "cost_estimate": cost_estimate,
        }
