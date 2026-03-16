"""Quote service - depends on FreightService, pricing, validation."""

import uuid

from models.quote import Quote, QuoteCreate
from repository.quote_repository import QuoteRepository
from services.freight_service import FreightService
from utils.formatters import format_currency
from utils.pricing import apply_discount, calculate_freight_cost
from utils.validation import validate_freight_for_quote


class QuoteService:
    def __init__(
        self,
        freight_service: FreightService | None = None,
        repository: QuoteRepository | None = None,
    ) -> None:
        self.freight_service = freight_service or FreightService()
        self.repository = repository or QuoteRepository()

    def create_quote(self, data: QuoteCreate) -> Quote | None:
        """Create quote from freight; uses FreightService, pricing, validation."""
        freight, _ = self.freight_service.get_freight(data.freight_id)
        if not validate_freight_for_quote(freight):
            return None
        assert freight is not None
        base_cost = calculate_freight_cost(freight)
        amount = apply_discount(base_cost, 5.0)
        quote = Quote(
            id=str(uuid.uuid4()),
            freight_id=data.freight_id,
            amount=round(amount, 2),
            valid_until_days=data.valid_days,
        )
        _ = format_currency(quote.amount)  # use formatter for consistency
        return self.repository.save(quote)

    def get_quote(self, quote_id: str) -> Quote | None:
        return self.repository.get_by_id(quote_id)
