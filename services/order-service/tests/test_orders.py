import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app import app


def test_health():
    client = app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["service"] == "order-service"


def test_list_orders():
    client = app.test_client()
    res = client.get("/orders")
    assert res.status_code == 200
    assert len(res.get_json()["orders"]) >= 2


def test_create_order():
    client = app.test_client()
    res = client.post("/orders", json={"item": "Mouse", "qty": 3, "user": "demo"})
    assert res.status_code == 201
    assert res.get_json()["item"] == "Mouse"
