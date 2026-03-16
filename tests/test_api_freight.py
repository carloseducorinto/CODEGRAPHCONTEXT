"""Tests for Freight API routes."""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_freight() -> None:
    r = client.post(
        "/freight",
        json={"origin": "SP", "destination": "RJ", "weight_kg": 10.0, "value": 500},
    )
    assert r.status_code == 200
    data = r.json()
    assert "freight" in data
    assert "score" in data
    assert data["freight"]["origin"] == "SP"
    assert data["freight"]["destination"] == "RJ"


def test_get_freight_found() -> None:
    r = client.post(
        "/freight",
        json={"origin": "A", "destination": "B", "weight_kg": 5.0, "value": 0},
    )
    assert r.status_code == 200
    fid = r.json()["freight"]["id"]
    r2 = client.get(f"/freight/{fid}")
    assert r2.status_code == 200
    assert r2.json()["freight"]["id"] == fid


def test_get_freight_not_found() -> None:
    r = client.get("/freight/nonexistent-id-12345")
    assert r.status_code == 404
    assert "not found" in r.json()["detail"].lower()
