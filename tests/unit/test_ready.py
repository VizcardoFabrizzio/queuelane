"""readiness endpoint tests"""

import pytest
from fastapi.testclient import TestClient

from queuelane.config import Settings
from queuelane.infrastructure.api.app import create_app
from queuelane.infrastructure.api.dependencies import check_database

pytestmark = pytest.mark.unit


def build_client(*, database_ok: bool) -> TestClient:
    app = create_app(Settings(_env_file=None))
    app.dependency_overrides[check_database] = lambda: database_ok
    return TestClient(app)


def test_ready_returns_ok_when_database_answers() -> None:
    with build_client(database_ok=True) as client:
        response = client.get("/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "checks": {"database": "ok"}}


def test_ready_returns_degraded_when_database_fails() -> None:
    with build_client(database_ok=False) as client:
        response = client.get("/ready")

    assert response.status_code == 503
    assert response.json() == {"status": "degraded", "checks": {"database": "error"}}


def test_openapi_describes_ready() -> None:
    with build_client(database_ok=True) as client:
        response = client.get("/openapi.json")

    assert response.status_code == 200
    ready_operation = response.json()["paths"]["/ready"]["get"]
    assert "503" in ready_operation["responses"]
