from pydantic import BaseModel, Field


class OrderCreate(BaseModel):
    """Schema para criar um pedido agregando frete e cotação."""
    freight_id: str
    quote_id: str
    customer_id: str = Field(min_length=1)


class Order(BaseModel):
    """Entidade Order - pedido com frete e cotação."""
    id: str
    freight_id: str
    quote_id: str
    customer_id: str
    total_amount: float = 0.0
