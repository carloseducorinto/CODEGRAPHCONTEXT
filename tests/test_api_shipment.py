"""Tests for Shipment API routes."""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _create_freight_and_quote(client: TestClient) -> tuple[str, str]:
    r = client.post("/freight", json={"origin": "SP", "destination": "RJ", "weight_kg": 10, "value": 0})
    fid = r.json()["freight"]["id"]
    r2 = client.post("/quote", json={"freight_id": fid, "valid_days": 7})
    qid = r2.json()["quote"]["id"]
    return fid, qid


def test_create_shipment() -> None:
    fid, qid = _create_freight_and_quote(client)
    r = client.post(
        "/shipment",
        json={"freight_id": fid, "quote_id": qid, "carrier": "Correios"},
    )
    assert r.status_code == 200
    assert r.json()["shipment"]["carrier"] == "Correios"


def test_create_shipment_freight_not_found() -> None:
    r = client.post(
        "/shipment",
        json={"freight_id": "nonexistent", "quote_id": "q1", "carrier": "C"},
    )
    assert r.status_code == 404


def test_get_shipment_and_details() -> None:
    fid, qid = _create_freight_and_quote(client)
    r = client.post("/shipment", json={"freight_id": fid, "quote_id": qid, "carrier": "C"})
    sid = r.json()["shipment"]["id"]
    r2 = client.get(f"/shipment/{sid}")
    assert r2.status_code == 200
    r3 = client.get(f"/shipment/{sid}/details")
    assert r3.status_code == 200
    assert "freight" in r3.json()
    assert "freight_score" in r3.json()


def test_get_shipment_not_found() -> None:
    r = client.get("/shipment/nonexistent-shipment-id")
    assert r.status_code == 404


def test_get_shipment_details_not_found() -> None:
    r = client.get("/shipment/nonexistent-id/details")
    assert r.status_code == 404
