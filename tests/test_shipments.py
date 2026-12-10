import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from datetime import datetime, timedelta
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from core.database import Base, get_db
from main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_fresh_supply.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_shipment_reduces_stock():
    valid_date = (datetime.utcnow() + timedelta(days=15)).isoformat()
    prod_res = client.post(
        "/api/inventory/products",
        json={
            "name": "Fresh Juice",
            "sku": "JUICE-500",
            "category": "Beverages",
            "quantity": 50,
            "unit_price": 4.0,
            "expiry_date": valid_date,
            "is_perishable": True,
        },
    )
    assert prod_res.status_code == 200
    product_id = prod_res.json()["id"]

    ship_res = client.post(
        "/api/shipments/",
        json={
            "tracking_code": "TRK-9001",
            "product_id": product_id,
            "quantity": 15,
            "destination": "Al-Ahsa Branch",
        },
    )
    assert ship_res.status_code == 200
    assert ship_res.json()["quantity"] == 15

    products_res = client.get("/api/inventory/products")
    assert products_res.status_code == 200
    target = [p for p in products_res.json() if p["id"] == product_id][0]
    assert target["quantity"] == 35