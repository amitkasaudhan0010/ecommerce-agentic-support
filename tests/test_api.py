
from fastapi.testclient import TestClient

from app.api.main import app

client = TestClient(app)


def test_homepage():
    response = client.get("/")

    assert response.status_code == 200
    assert "message" in response.json()


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_empty_message_is_rejected():
    response = client.post(
        "/api/v1/chat",
        json={
            "customer_id": "CUST-001",
            "conversation_id": "test-001",
            "message": "",
        },
    )

    assert response.status_code == 422
