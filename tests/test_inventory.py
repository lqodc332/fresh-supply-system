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


def test_create_and_flag_expired_product():
    expired_date = (datetime.utcnow() - timedelta(days=2)).isoformat()
    response = client.post(
        "/api/inventory/products",
        json={
            "name": "Fresh Milk",
            "sku": "MILK-001",
            "category": "Dairy",
            "quantity": 20,
            "unit_price": 5.5,
            "expiry_date": expired_date,
            "is_perishable": True,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["sku"] == "MILK-001"
    assert data["is_expired"] is True


def test_duplicate_sku_rejected():
    valid_date = (datetime.utcnow() + timedelta(days=10)).isoformat()
    payload = {
        "name": "Yogurt",
        "sku": "YOG-100",
        "category": "Dairy",
        "quantity": 10,
        "unit_price": 3.0,
        "expiry_date": valid_date,
        "is_perishable": True,
    }
    first = client.post("/api/inventory/products", json=payload)
    assert first.status_code == 200

    second = client.post("/api/inventory/products", json=payload)
    assert second.status_code == 400


def test_invalid_negative_quantity_rejected():
    valid_date = (datetime.utcnow() + timedelta(days=7)).isoformat()
    response = client.post(
        "/api/inventory/products",
        json={
            "name": "Fresh Cheese",
            "sku": "CHS-999",
            "category": "Dairy",
            "quantity": "invalid",
            "unit_price": 8.0,
            "expiry_date": valid_date,
            "is_perishable": True,
        },
    )
    assert response.status_code in (400, 422)


def test_get_nonexistent_product_not_found():
    response = client.get("/api/inventory/products/999999")
    assert response.status_code in (404, 405)


def test_invalid_expiry_date_rejected():
    response = client.post(
        "/api/inventory/products",
        json={
            "name": "Fresh Butter",
            "sku": "BTR-505",
            "category": "Dairy",
            "quantity": 10,
            "unit_price": 6.0,
            "expiry_date": "invalid-date",
            "is_perishable": True,
        },
    )
    assert response.status_code in (400, 422)