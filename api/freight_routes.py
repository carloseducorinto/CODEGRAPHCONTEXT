"""API routes for Freight - HTTP layer."""

from fastapi import APIRouter, HTTPException

from models.freight import Freight, FreightCreate
from services.freight_service import FreightService

router = APIRouter(prefix="/freight", tags=["freight"])
service = FreightService()


@router.post("", response_model=dict)
def create_freight(data: FreightCreate) -> dict:
    """Create a new freight. Returns freight with score."""
    freight, score = service.create_freight(data)
    return {"freight": freight.model_dump(), "score": score}


@router.get("/{freight_id}", response_model=dict)
def get_freight(freight_id: str) -> dict:
    """Get freight by id with its score."""
    freight, score = service.get_freight(freight_id)
    if freight is None:
        raise HTTPException(status_code=404, detail="Freight not found")
    return {"freight": freight.model_dump(), "score": score}
