"""job validation tests"""

from datetime import UTC, datetime, timedelta
from typing import cast

import pytest

from queuelane.domain.entities import JobType, QueueName
from queuelane.domain.errors import (
    InvalidJobRequest,
    InvalidJobType,
    InvalidPayload,
    InvalidQueue,
    PayloadTooLarge,
)
from queuelane.domain.validation import (
    parse_job_type,
    parse_queue,
    validate_job_submission,
    validate_payload,
)

pytestmark = pytest.mark.unit


@pytest.mark.parametrize(
    ("value", "expected"),
    [("echo", JobType.ECHO), ("webhook", JobType.WEBHOOK)],
)
def test_parse_job_type_accepts_supported_values(value: str, expected: JobType) -> None:
    assert parse_job_type(value) is expected


def test_parse_job_type_rejects_unknown_value() -> None:
    with pytest.raises(InvalidJobType):
        parse_job_type("email")


@pytest.mark.parametrize(
    ("value", "expected"),
    [("default", QueueName.DEFAULT), ("low", QueueName.LOW)],
)
def test_parse_queue_accepts_supported_values(value: str, expected: QueueName) -> None:
    assert parse_queue(value) is expected


def test_parse_queue_rejects_unknown_value() -> None:
    with pytest.raises(InvalidQueue):
        parse_queue("high")


def test_validate_job_submission_accepts_valid_request() -> None:
    validate_job_submission(
        JobType.ECHO,
        {"message": "hello"},
        max_retries=0,
        timeout_seconds=60,
        scheduled_at=datetime.now(UTC) + timedelta(minutes=5),
        idempotency_key="k" * 128,
    )


@pytest.mark.parametrize(
    "options",
    [
        {"max_retries": -1},
        {"max_retries": 11},
        {"timeout_seconds": 0},
        {"timeout_seconds": 61},
        {"scheduled_at": datetime(2026, 12, 31, 12, 0)},
        {"idempotency_key": ""},
        {"idempotency_key": "x" * 129},
    ],
)
def test_validate_job_submission_rejects_invalid_options(options: dict[str, object]) -> None:
    with pytest.raises(InvalidJobRequest):
        validate_job_submission(
            JobType.ECHO,
            {"message": "hello"},
            **({"max_retries": 3, "timeout_seconds": 30} | options),
        )


@pytest.mark.parametrize(
    "payload",
    [{"message": "hello"}, {"message": "x" * 1024}],
)
def test_validate_echo_accepts_valid_payload(payload: dict[str, object]) -> None:
    validate_payload(JobType.ECHO, payload)


@pytest.mark.parametrize(
    "payload",
    [{}, {"message": ""}, {"message": "x" * 1025}, {"message": 5}],
)
def test_validate_echo_rejects_invalid_payload(payload: dict[str, object]) -> None:
    with pytest.raises(InvalidPayload):
        validate_payload(JobType.ECHO, payload)


def test_validate_payload_rejects_oversized_payload() -> None:
    with pytest.raises(PayloadTooLarge):
        validate_payload(JobType.ECHO, {"message": "x" * 17_000})


def test_validate_payload_rejects_non_json_values() -> None:
    with pytest.raises(InvalidPayload):
        validate_payload(JobType.ECHO, {"message": object()})


def test_validate_payload_rejects_unknown_job_type() -> None:
    with pytest.raises(InvalidJobType):
        validate_payload(cast(JobType, "unknown"), {})


@pytest.mark.parametrize(
    "payload",
    [
        {"url": "https://example.com/hook"},
        {
            "url": "https://example.com/hook",
            "method": "POST",
            "headers": {"X-Callback": "queuelane"},
            "body": {"event": "job.created"},
        },
        {"url": "https://example.com/hook", "headers": None},
    ],
)
def test_validate_webhook_accepts_valid_payload(payload: dict[str, object]) -> None:
    validate_payload(JobType.WEBHOOK, payload)


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"url": 123},
        {"url": "https://example.com/" + "a" * 2048},
        {"url": "ftp://example.com/hook"},
        {"url": "https:///hook"},
        {"url": "https://example.com/hook", "method": "TRACE"},
        {"url": "https://example.com/hook", "method": 5},
        {"url": "https://example.com/hook", "headers": []},
        {"url": "https://example.com/hook", "headers": {"X-Test": 5}},
        {"url": "https://example.com/hook", "headers": {"X-Test": "ok\r\nbad"}},
        {"url": "https://example.com/hook", "headers": {"X-Test": "x" * 513}},
        {
            "url": "https://example.com/hook",
            "headers": {f"X-Header-{index}": "value" for index in range(21)},
        },
    ],
)
def test_validate_webhook_rejects_invalid_payload(payload: dict[str, object]) -> None:
    with pytest.raises(InvalidPayload):
        validate_payload(JobType.WEBHOOK, payload)


def test_validate_webhook_rejects_oversized_body() -> None:
    with pytest.raises(InvalidPayload):
        validate_payload(
            JobType.WEBHOOK,
            {"url": "https://example.com/hook", "body": {"text": "x" * 9_000}},
        )


def test_validate_webhook_rejects_non_json_body() -> None:
    with pytest.raises(InvalidPayload):
        validate_payload(
            JobType.WEBHOOK,
            {"url": "https://example.com/hook", "body": object()},
        )
