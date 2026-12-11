from decimal import Decimal
import pytest
from fastapi.testclient import TestClient
from main import app, calculate_fee

client = TestClient(app)


@pytest.mark.parametrize("amt,expected", [
    (Decimal("10.00"), Decimal("2.00")),
    (Decimal("50.00"), Decimal("2.00")),
    (Decimal("66.67"), Decimal("2.00")),
    (Decimal("100.00"), Decimal("3.00")),
    (Decimal("1000.00"), Decimal("30.00")),
])
def test_fee(amt, expected):
    assert calculate_fee(amt) == expected


def test_api_flow():
    assert client.get("/health").status_code == 200
    assert client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": 5}).status_code == 400
    assert client.post("/transfers", json={"customerId": 1, "recipientId": 3, "amount": 50}).status_code == 400

    res = client.post("/transfers", json={"customerId": 1, "recipientId": 1, "amount": 100})
    assert res.status_code == 201 and res.json()["fee"] == "3.00"
    tid = res.json()["id"]

    assert client.patch(f"/transfers/{tid}/cancel").status_code == 200
    assert client.patch(f"/transfers/{tid}/cancel").status_code == 409