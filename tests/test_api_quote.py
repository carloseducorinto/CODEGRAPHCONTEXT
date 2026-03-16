"""Tests for Quote API routes."""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_quote_needs_existing_freight() -> None:
    r = client.post("/freight", json={"origin": "SP", "destination": "RJ", "weight_kg": 10, "value": 0})
    assert r.status_code == 200
    fid = r.json()["freight"]["id"]
    r2 = client.post("/quote", json={"freight_id": fid, "valid_days": 7})
    assert r2.status_code == 200
    assert "quote" in r2.json()
    assert r2.json()["quote"]["freight_id"] == fid


def test_create_quote_freight_not_found() -> None:
    r = client.post("/quote", json={"freight_id": "nonexistent", "valid_days": 7})
    assert r.status_code == 404


def test_get_quote_found() -> None:
    r = client.post("/freight", json={"origin": "A", "destination": "B", "weight_kg": 1, "value": 0})
    fid = r.json()["freight"]["id"]
    r2 = client.post("/quote", json={"freight_id": fid, "valid_days": 7})
    qid = r2.json()["quote"]["id"]
    r3 = client.get(f"/quote/{qid}")
    assert r3.status_code == 200
    assert r3.json()["quote"]["id"] == qid


def test_get_quote_not_found() -> None:
    r = client.get("/quote/nonexistent-quote-id")
    assert r.status_code == 404
