from fastapi.testclient import TestClient

from identity_service.main import create_app


def test_health_returns_ok(monkeypatch):
    monkeypatch.setenv("IDENTITY_LOG_LEVEL", "INFO")
    client = TestClient(create_app())

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
