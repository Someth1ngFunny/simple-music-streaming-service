import pytest
from fastapi.testclient import TestClient

from app.main import app

ALLOWED = "http://localhost:3000"


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)


def test_preflight_from_frontend_is_allowed(client):
    response = client.options(
        "/tracks/1",
        headers={"Origin": ALLOWED, "Access-Control-Request-Method": "PATCH"},
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ALLOWED
    assert response.headers["access-control-allow-credentials"] == "true"
    assert "PATCH" in response.headers["access-control-allow-methods"]


def test_preflight_from_unknown_origin_is_rejected(client):
    response = client.options(
        "/tracks/1",
        headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "PATCH"},
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_regular_response_names_the_exact_origin(client):
    response = client.get("/health", headers={"Origin": ALLOWED})

    assert response.headers["access-control-allow-origin"] == ALLOWED
    assert response.headers["access-control-allow-credentials"] == "true"


def test_unknown_origin_gets_no_cors_headers(client):
    response = client.get("/health", headers={"Origin": "https://evil.example"})

    assert response.status_code == 200
    assert "access-control-allow-origin" not in response.headers
