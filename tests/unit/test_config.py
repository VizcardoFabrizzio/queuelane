"""Settings validation tests."""

import pytest
from pydantic import ValidationError

from queuelane.config import Settings, get_settings

pytestmark = pytest.mark.unit


def test_defaults_are_consistent() -> None:
    settings = Settings(_env_file=None)

    assert settings.http_port == 8000
    assert settings.metrics_port == 9090
    assert settings.job_default_max_retries == 3
    assert settings.job_max_retries == 10
    assert settings.max_payload_bytes <= settings.max_body_bytes
    assert (
        settings.database_url == "postgresql+psycopg://queuelane:queuelane@localhost:5432/queuelane"
    )


def test_environment_overrides_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HTTP_PORT", "9000")
    monkeypatch.setenv("ENABLE_DOCS", "false")
    monkeypatch.setenv("JOB_DEFAULT_MAX_RETRIES", "2")

    settings = Settings(_env_file=None)

    assert settings.http_port == 9000
    assert settings.enable_docs is False
    assert settings.job_default_max_retries == 2


def test_rejects_default_retries_above_maximum() -> None:
    with pytest.raises(ValidationError, match="JOB_DEFAULT_MAX_RETRIES"):
        Settings(_env_file=None, job_default_max_retries=5, job_max_retries=3)


def test_rejects_payload_larger_than_body_limit() -> None:
    with pytest.raises(ValidationError, match="MAX_PAYLOAD_BYTES"):
        Settings(_env_file=None, max_body_bytes=4096, max_payload_bytes=8192)


def test_rejects_invalid_redis_url() -> None:
    with pytest.raises(ValidationError, match="redis://"):
        Settings(_env_file=None, redis_url="http://localhost:6379/0")


def test_database_url_escapes_credentials() -> None:
    settings = Settings(_env_file=None, db_user="user name", db_password="p@ss/word")

    assert "user+name:p%40ss%2Fword@" in settings.database_url


def test_get_settings_is_cached() -> None:
    get_settings.cache_clear()
    first = get_settings()
    second = get_settings()

    assert first is second

    get_settings.cache_clear()
