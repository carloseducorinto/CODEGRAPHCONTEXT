"""Service layer - orchestrates repository and scoring."""

import uuid

from models.freight import Freight, FreightCreate
from repository.freight_repository import FreightRepository
from utils.scoring import calculate_score


class FreightService:
    """Orchestrates freight operations: repository + scoring."""

    def __init__(self, repository: FreightRepository | None = None) -> None:
        self.repository = repository or FreightRepository()

    def create_freight(self, data: FreightCreate) -> tuple[Freight, float]:
        """Create freight, persist, calculate score, return freight and score."""
        freight = Freight(id=str(uuid.uuid4()), **data.model_dump())
        saved = self.repository.save(freight)
        score = calculate_score(saved)
        return saved, score

    def get_freight(self, freight_id: str) -> tuple[Freight | None, float | None]:
        """Get freight by id and its score. Returns (None, None) if not found."""
        freight = self.repository.get_by_id(freight_id)
        if freight is None:
            return None, None
        score = calculate_score(freight)
        return freight, score
