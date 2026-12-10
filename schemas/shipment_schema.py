from datetime import datetime
from typing import Optional
from pydantic import BaseModel

class ShipmentBase(BaseModel):
    tracking_code: str
    product_id: int
    quantity: int
    destination: str

class ShipmentCreate(ShipmentBase):
    pass

class ShipmentUpdate(BaseModel):
    status: Optional[str] = None
    destination: Optional[str] = None

class ShipmentResponse(ShipmentBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True