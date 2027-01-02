"""job input validation rules"""

import json
from datetime import datetime
from urllib.parse import urlparse

from queuelane.domain.entities import JobType, QueueName
from queuelane.domain.errors import (
    InvalidJobRequest,
    InvalidJobType,
    InvalidPayload,
    InvalidQueue,
    PayloadTooLarge,
)

MAX_RETRIES = 10
MAX_TIMEOUT_SECONDS = 60
MAX_IDEMPOTENCY_KEY_LENGTH = 128
MAX_PAYLOAD_BYTES = 16_384
MAX_MESSAGE_LENGTH = 1_024
MAX_URL_LENGTH = 2_048
MAX_HEADERS = 20
MAX_HEADER_VALUE_LENGTH = 512
MAX_WEBHOOK_BODY_BYTES = 8_192
WEBHOOK_METHODS = frozenset({"GET", "POST", "PUT", "PATCH", "DELETE"})


def parse_job_type(value: str) -> JobType:
    """convert a job type string to the supported enum value"""

    try:
        return JobType(value)
    except ValueError as err:
        raise InvalidJobType("unsupported job type") from err


def parse_queue(value: str) -> QueueName:
    """convert a queue name string to the supported enum value"""

    try:
        return QueueName(value)
    except ValueError as err:
        raise InvalidQueue("unknown queue") from err


def validate_job_submission(
    job_type: JobType,
    payload: dict[str, object],
    *,
    max_retries: int,
    timeout_seconds: int,
    scheduled_at: datetime | None = None,
    idempotency_key: str | None = None,
) -> None:
    """validate payload, options and request metadata for a new job"""

    if not 0 <= max_retries <= MAX_RETRIES:
        raise InvalidJobRequest("max_retries must be between 0 and 10")
    if not 1 <= timeout_seconds <= MAX_TIMEOUT_SECONDS:
        raise InvalidJobRequest("timeout_seconds must be between 1 and 60")
    if scheduled_at is not None and scheduled_at.tzinfo is None:
        raise InvalidJobRequest("scheduled_at must include a timezone")
    if idempotency_key is not None and not 1 <= len(idempotency_key) <= MAX_IDEMPOTENCY_KEY_LENGTH:
        raise InvalidJobRequest("idempotency key must be between 1 and 128 characters")
    validate_payload(job_type, payload)


def validate_payload(job_type: JobType, payload: dict[str, object]) -> None:
    """validate payload size and shape for the selected job type"""

    if _json_size(payload) > MAX_PAYLOAD_BYTES:
        raise PayloadTooLarge("payload exceeds 16 KB")
    if job_type is JobType.ECHO:
        _validate_echo(payload)
        return
    if job_type is JobType.WEBHOOK:
        _validate_webhook(payload)
        return
    raise InvalidJobType("unsupported job type")


def _validate_echo(payload: dict[str, object]) -> None:
    message = payload.get("message")
    if not isinstance(message, str) or not 1 <= len(message) <= MAX_MESSAGE_LENGTH:
        raise InvalidPayload("echo payload requires a message between 1 and 1024 characters")


def _validate_webhook(payload: dict[str, object]) -> None:
    url = payload.get("url")
    if not isinstance(url, str) or not 1 <= len(url) <= MAX_URL_LENGTH:
        raise InvalidPayload("webhook payload requires a URL of at most 2048 characters")
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise InvalidPayload("webhook URL must use http or https")

    method = payload.get("method", "POST")
    if not isinstance(method, str) or method not in WEBHOOK_METHODS:
        raise InvalidPayload("webhook method must be GET, POST, PUT, PATCH or DELETE")

    _validate_headers(payload.get("headers"))

    if "body" in payload and _json_size(payload["body"]) > MAX_WEBHOOK_BODY_BYTES:
        raise InvalidPayload("webhook body exceeds 8 KB")


def _validate_headers(headers: object) -> None:
    if headers is None:
        return
    if not isinstance(headers, dict):
        raise InvalidPayload("webhook headers must be an object")
    if len(headers) > MAX_HEADERS:
        raise InvalidPayload("webhook payload allows at most 20 headers")
    for name, value in headers.items():
        if not isinstance(name, str) or not isinstance(value, str):
            raise InvalidPayload("webhook header names and values must be strings")
        if any(char in name or char in value for char in "\r\n"):
            raise InvalidPayload("webhook headers must not contain line breaks")
        if len(value) > MAX_HEADER_VALUE_LENGTH:
            raise InvalidPayload("webhook header values must be at most 512 characters")


def _json_size(value: object) -> int:
    try:
        encoded = json.dumps(
            value,
            ensure_ascii=False,
            separators=(",", ":"),
            sort_keys=True,
        ).encode("utf-8")
    except (TypeError, ValueError) as err:
        raise InvalidPayload("payload must be JSON serializable") from err
    return len(encoded)
