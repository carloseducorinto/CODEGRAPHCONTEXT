"""Tests for Order API routes."""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _create_freight_quote(client: TestClient) -> tuple[str, str]:
    r = client.post("/freight", json={"origin": "SP", "destination": "RJ", "weight_kg": 10, "value": 0})
    fid = r.json()["freight"]["id"]
    r2 = client.post("/quote", json={"freight_id": fid, "valid_days": 7})
    qid = r2.json()["quote"]["id"]
    return fid, qid


def test_create_order() -> None:
    fid, qid = _create_freight_quote(client)
    r = client.post(
        "/order",
        json={"freight_id": fid, "quote_id": qid, "customer_id": "C001"},
    )
    assert r.status_code == 200
    assert r.json()["order"]["customer_id"] == "C001"


def test_create_order_not_found() -> None:
    r = client.post(
        "/order",
        json={"freight_id": "f", "quote_id": "q", "customer_id": "C001"},
    )
    assert r.status_code == 404


def test_get_order_and_details() -> None:
    fid, qid = _create_freight_quote(client)
    r = client.post("/order", json={"freight_id": fid, "quote_id": qid, "customer_id": "C1"})
    oid = r.json()["order"]["id"]
    r2 = client.get(f"/order/{oid}")
    assert r2.status_code == 200
    r3 = client.get(f"/order/{oid}/details")
    assert r3.status_code == 200
    assert "total_formatted" in r3.json()
    assert "cost_estimate" in r3.json()


def test_get_order_not_found() -> None:
    r = client.get("/order/nonexistent-order-id")
    assert r.status_code == 404


def test_get_order_details_not_found() -> None:
    r = client.get("/order/nonexistent-id/details")
    assert r.status_code == 404
