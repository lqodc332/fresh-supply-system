from datetime import datetime
from sqlalchemy.orm import Session
from models.product import Product
from schemas.product_schema import ProductCreate, ProductUpdate

def check_and_flag_expired_products(db: Session):
    now = datetime.utcnow()
    expired_items = db.query(Product).filter(
        Product.expiry_date < now,
        Product.is_expired == False
    ).all()
    for item in expired_items:
        item.is_expired = True
    db.commit()
    return len(expired_items)

def create_product(db: Session, product: ProductCreate):
    db_product = Product(**product.dict())
    if db_product.expiry_date < datetime.utcnow():
        db_product.is_expired = True
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product