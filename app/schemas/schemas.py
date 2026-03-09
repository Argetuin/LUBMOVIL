from pydantic import BaseModel
from typing import Optional

class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None

class ProductCreate(ProductBase):
    units_per_box: int
    box_price_usd: float

class ProductAddStock(BaseModel):
    units_to_add: int
    new_box_price_usd: float

class ProductResponse(ProductBase):
    id: int
    units_per_box: int
    box_price_usd: float
    unit_cost_usd: float
    stock_units: int
    is_active: bool

    class Config:
        from_attributes = True
