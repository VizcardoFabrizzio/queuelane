"""Structured logging tests."""

import json

import pytest
import structlog

from queuelane.logging import configure_logging

pytestmark = pytest.mark.unit


def test_configure_logging_emits_json(capsys: pytest.CaptureFixture[str]) -> None:
    configure_logging("info")

    structlog.get_logger("queuelane.test").info("test_event", answer=42)

    output = capsys.readouterr().out.strip().splitlines()
    payload = json.loads(output[-1])

    assert payload["event"] == "test_event"
    assert payload["answer"] == 42
    assert payload["level"] == "info"
    assert payload["logger"] == "queuelane.test"
    assert "timestamp" in payload
