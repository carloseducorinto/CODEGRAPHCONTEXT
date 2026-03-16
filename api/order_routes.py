"""API routes for Order."""

from fastapi import APIRouter, HTTPException

from models.order import OrderCreate
from services.order_service import OrderService

router = APIRouter(prefix="/order", tags=["order"])
service = OrderService()


@router.post("", response_model=dict)
def create_order(data: OrderCreate) -> dict:
    order = service.create_order(data)
    if order is None:
        raise HTTPException(
            status_code=404,
            detail="Freight or Quote not found",
        )
    return {"order": order.model_dump()}


@router.get("/{order_id}", response_model=dict)
def get_order(order_id: str) -> dict:
    order = service.get_order(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"order": order.model_dump()}


@router.get("/{order_id}/details", response_model=dict)
def get_order_full_details(order_id: str) -> dict:
    result = service.get_order_full_details(order_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Order not found")
    return result
