
from app import app

def test_home_page():
    client = app.test_client()
    response = client.get("/")
    assert response.status_code == 200

def test_empty_request():
    client = app.test_client()
    response = client.post(
        "/api/analyze",
        json={"request": ""}
    )
    assert response.status_code == 400

def test_long_request():
    client = app.test_client()
    response = client.post(
        "/api/analyze",
        json={"request": "A" * 12001}
    )
    assert response.status_code == 400

def test_health():
    client = app.test_client()
    response = client.get("/health")
    assert response.status_code == 200