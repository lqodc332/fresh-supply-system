from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from core.database import get_db
from models.shipment import Shipment
from schemas.shipment_schema import ShipmentCreate, ShipmentUpdate, ShipmentResponse
from services.logistic_service import create_shipment, update_shipment_status

router = APIRouter()

@router.post("/", response_model=ShipmentResponse)
def create_new_shipment(shipment: ShipmentCreate, db: Session = Depends(get_db)):
    existing = db.query(Shipment).filter(Shipment.tracking_code == shipment.tracking_code).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tracking code already exists"
        )
    return create_shipment(db=db, shipment=shipment)

@router.get("/", response_model=List[ShipmentResponse])
def list_shipments(db: Session = Depends(get_db)):
    return db.query(Shipment).all()

@router.patch("/{shipment_id}", response_model=ShipmentResponse)
def patch_shipment(shipment_id: int, shipment_update: ShipmentUpdate, db: Session = Depends(get_db)):
    return update_shipment_status(db=db, shipment_id=shipment_id, shipment_update=shipment_update)