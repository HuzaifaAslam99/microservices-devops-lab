import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from app import app


def test_health():
    client = app.test_client()
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json()["service"] == "auth-service"


def test_login_success():
    client = app.test_client()
    res = client.post("/login", json={"username": "admin", "password": "admin123"})
    assert res.status_code == 200
    assert res.get_json()["authenticated"] is True


def test_login_failure():
    client = app.test_client()
    res = client.post("/login", json={"username": "admin", "password": "wrong"})
    assert res.status_code == 401
