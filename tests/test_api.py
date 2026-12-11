from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import get_db
from app.main import app
from app.models import Base, Customer, Recipient, Transfer


@pytest.fixture
def client():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    TestingSession = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    Base.metadata.create_all(engine)
    with TestingSession() as session:
        session.add_all([Customer(id=1, name="Amina Test", email="amina@example.test"), Customer(id=2, name="Other Test", email="other@example.test")])
        session.add_all([Recipient(id=1, customer_id=1, name="Sam Test", email="sam@example.test"), Recipient(id=2, customer_id=2, name="Alex Test", email="alex@example.test")])
        session.add(Transfer(id=1, customer_id=1, recipient_id=1, amount=Decimal("20"), fee=Decimal("2"), total=Decimal("22"), status="PAID"))
        session.commit()

    def override_get_db():
        with TestingSession() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_create_transfer_calculates_fee_and_saves_pending(client):
    response = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "100.00"})
    assert response.status_code == 201
    body = response.json()
    assert body["fee"] == "3.00"
    assert body["total"] == "103.00"
    assert body["status"] == "PENDING"


def test_health_and_transfer_lookup(client):
    assert client.get("/health").json() == {"status": "ok"}
    response = client.get("/transfers/1")
    assert response.status_code == 200
    assert response.json()["status"] == "PAID"


def test_invalid_amount_returns_400(client):
    response = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "9.99"})
    assert response.status_code == 400
    assert "amount" in response.json()["detail"]


def test_recipient_must_belong_to_customer(client):
    response = client.post("/transfers", json={"customerId": 1, "recipientId": 2, "amount": "10.00"})
    assert response.status_code == 400
    assert "does not belong" in response.json()["detail"]


def test_cancel_pending_transfer_and_conflict_afterwards(client):
    first = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": "10.00"})
    transfer_id = first.json()["id"]
    assert client.patch(f"/transfers/{transfer_id}/cancel").json()["status"] == "CANCELLED"
    assert client.patch(f"/transfers/{transfer_id}/cancel").status_code == 409
