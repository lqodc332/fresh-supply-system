from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.sql import func
from core.database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    sku = Column(String(50), unique=True, index=True, nullable=False)
    category = Column(String(50), nullable=False)
    quantity = Column(Integer, default=0)
    unit_price = Column(Float, nullable=False)
    expiry_date = Column(DateTime, nullable=False)
    is_perishable = Column(Boolean, default=True)
    is_expired = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())