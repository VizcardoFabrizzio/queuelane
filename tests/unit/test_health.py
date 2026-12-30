"""Health endpoint tests."""

import pytest
from fastapi.testclient import TestClient

from queuelane.config import Settings
from queuelane.infrastructure.api.app import create_app

pytestmark = pytest.mark.unit


def build_client(*, enable_docs: bool = True) -> TestClient:
    settings = Settings(_env_file=None, enable_docs=enable_docs)
    return TestClient(create_app(settings))


def test_health_returns_ok() -> None:
    with build_client() as client:
        response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_docs_can_be_disabled() -> None:
    with build_client(enable_docs=False) as client:
        docs_response = client.get("/docs")
        openapi_response = client.get("/openapi.json")

    assert docs_response.status_code == 404
    assert openapi_response.status_code == 404


def test_openapi_describes_health() -> None:
    with build_client() as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "/health" in response.json()["paths"]
