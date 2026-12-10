from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class ProductBase(BaseModel):
    name: str
    sku: str
    category: str
    quantity: int = 0
    unit_price: float
    expiry_date: datetime
    is_perishable: bool = True

class ProductCreate(ProductBase):
    pass

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    quantity: Optional[int] = None
    unit_price: Optional[float] = None
    expiry_date: Optional[datetime] = None
    is_perishable: Optional[bool] = None
    is_expired: Optional[bool] = None

class ProductResponse(ProductBase):
    id: int
    is_expired: bool

    class Config:
        from_attributes = True