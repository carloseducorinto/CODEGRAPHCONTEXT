from pydantic import BaseModel, Field


class QuoteCreate(BaseModel):
    """Schema para criar uma cotação vinculada a um frete."""
    freight_id: str
    valid_days: int = Field(default=7, ge=1, le=30)


class Quote(BaseModel):
    """Entidade Quote com valor calculado a partir do frete."""
    id: str
    freight_id: str
    amount: float
    valid_until_days: int = 7
