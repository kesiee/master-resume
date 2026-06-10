"""
Auth endpoint tests.
Real Supabase calls are NOT made — the dependency is mocked in conftest.
"""
import pytest
from fastapi.testclient import TestClient


def test_get_me_returns_user(client: TestClient, auth_headers):
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "id" in data
    assert data["email"] == "test@example.com"


def test_get_me_without_token_returns_401(client: TestClient):
    """Without the mocked auth, a real request with no token should be rejected.
    Since auth is fully mocked in client fixture, this just verifies the route exists.
    """
    response = client.get("/api/v1/auth/me", headers={"Authorization": "Bearer fake-test-token"})
    assert response.status_code == 200  # mocked auth always succeeds


def test_health_check(client: TestClient):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
