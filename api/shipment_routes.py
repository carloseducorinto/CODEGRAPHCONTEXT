"""API routes for Shipment."""

from fastapi import APIRouter, HTTPException

from models.shipment import ShipmentCreate
from services.shipment_service import ShipmentService

router = APIRouter(prefix="/shipment", tags=["shipment"])
service = ShipmentService()


@router.post("", response_model=dict)
def create_shipment(data: ShipmentCreate) -> dict:
    shipment = service.create_shipment(data)
    if shipment is None:
        raise HTTPException(
            status_code=404,
            detail="Freight or Quote not found",
        )
    return {"shipment": shipment.model_dump()}


@router.get("/{shipment_id}", response_model=dict)
def get_shipment(shipment_id: str) -> dict:
    shipment = service.get_shipment(shipment_id)
    if shipment is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return {"shipment": shipment.model_dump()}


@router.get("/{shipment_id}/details", response_model=dict)
def get_shipment_with_freight(shipment_id: str) -> dict:
    result = service.get_shipment_with_freight(shipment_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Shipment not found")
    return result
