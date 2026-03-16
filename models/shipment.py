from pydantic import BaseModel, Field


class ShipmentCreate(BaseModel):
    """Schema para criar um envio."""
    freight_id: str
    quote_id: str
    carrier: str = Field(min_length=1)


class Shipment(BaseModel):
    """Entidade Shipment - rastreio de entrega."""
    id: str
    freight_id: str
    quote_id: str
    carrier: str
    status: str = "pending"
