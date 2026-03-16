"""API routes for Quote."""

from fastapi import APIRouter, HTTPException

from models.quote import QuoteCreate
from services.quote_service import QuoteService

router = APIRouter(prefix="/quote", tags=["quote"])
service = QuoteService()


@router.post("", response_model=dict)
def create_quote(data: QuoteCreate) -> dict:
    quote = service.create_quote(data)
    if quote is None:
        raise HTTPException(status_code=404, detail="Freight not found or invalid")
    return {"quote": quote.model_dump()}


@router.get("/{quote_id}", response_model=dict)
def get_quote(quote_id: str) -> dict:
    quote = service.get_quote(quote_id)
    if quote is None:
        raise HTTPException(status_code=404, detail="Quote not found")
    return {"quote": quote.model_dump()}
