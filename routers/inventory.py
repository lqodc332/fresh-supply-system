from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from core.database import get_db
from models.product import Product
from schemas.product_schema import ProductCreate, ProductResponse
from services.inventory_service import create_product, check_and_flag_expired_products

router = APIRouter()

@router.post("/products", response_model=ProductResponse)
def add_product(product: ProductCreate, db: Session = Depends(get_db)):
    existing = db.query(Product).filter(Product.sku == product.sku).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="SKU already exists"
        )
    return create_product(db=db, product=product)

@router.get("/products", response_model=List[ProductResponse])
def list_products(db: Session = Depends(get_db)):
    check_and_flag_expired_products(db=db)
    return db.query(Product).all()

@router.post("/check-expired")
def run_expiry_check(db: Session = Depends(get_db)):
    flagged_count = check_and_flag_expired_products(db=db)
    return {"flagged_expired_count": flagged_count}