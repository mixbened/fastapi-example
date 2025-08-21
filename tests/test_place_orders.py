from starlette.testclient import TestClient


def test_create_order(client: TestClient):
    payload = {
        "type": "limit",
        "side": "buy",
        "instrument": "ABC123456789",
        "quantity": 3,
        "limit_price": 30.5,
    }
    response = client.post("/orders", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data == payload
