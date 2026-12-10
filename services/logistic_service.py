from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from models.product import Product
from models.shipment import Shipment
from schemas.shipment_schema import ShipmentCreate, ShipmentUpdate

def create_shipment(db: Session, shipment: ShipmentCreate):
    product = db.query(Product).filter(Product.id == shipment.product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    if product.is_expired:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot ship expired product"
        )
    if product.quantity < shipment.quantity:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Insufficient stock quantity"
        )

    product.quantity -= shipment.quantity
    db_shipment = Shipment(**shipment.dict())
    db.add(db_shipment)
    db.commit()
    db.refresh(db_shipment)
    return db_shipment

def update_shipment_status(db: Session, shipment_id: int, shipment_update: ShipmentUpdate):
    db_shipment = db.query(Shipment).filter(Shipment.id == shipment_id).first()
    if not db_shipment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shipment not found"
        )
    if shipment_update.status is not None:
        db_shipment.status = shipment_update.status
    if shipment_update.destination is not None:
        db_shipment.destination = shipment_update.destination
    db.commit()
    db.refresh(db_shipment)
    return db_shipment