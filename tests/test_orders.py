from starlette.testclient import TestClient


def test_read_orders(client: TestClient):
    response = client.get("/orders")
    assert response.status_code == 200
