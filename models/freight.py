from pydantic import BaseModel, Field


class FreightCreate(BaseModel):
    """Schema para criar um novo frete."""
    origin: str
    destination: str
    weight_kg: float = Field(gt=0)
    value: float = Field(default=0.0, ge=0)


class Freight(BaseModel):
    """Entidade Freight com todos os campos."""
    id: str
    origin: str
    destination: str
    weight_kg: float
    value: float = 0.0
