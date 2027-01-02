"""domain entities and enums"""

from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class JobType(StrEnum):
    WEBHOOK = "webhook"
    ECHO = "echo"


class QueueName(StrEnum):
    DEFAULT = "default"
    LOW = "low"


class JobStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    COMPLETED = "completed"
    DEAD_LETTER = "dead_letter"
    CANCELLED = "cancelled"


class AttemptStatus(StrEnum):
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


@dataclass(frozen=True, slots=True)
class Job:
    id: UUID
    type: JobType
    queue: QueueName
    status: JobStatus
    payload: dict[str, object]
    max_retries: int
    attempts: int
    timeout_seconds: int
    created_by_key_id: UUID
    created_at: datetime
    updated_at: datetime
    result: dict[str, object] | None = None
    last_error: str | None = None
    scheduled_at: datetime | None = None
    started_at: datetime | None = None
    finished_at: datetime | None = None
    celery_task_id: str | None = None


@dataclass(frozen=True, slots=True)
class JobAttempt:
    job_id: UUID
    attempt_no: int
    status: AttemptStatus
    started_at: datetime
    id: int | None = None
    celery_task_id: str | None = None
    finished_at: datetime | None = None
    duration_ms: int | None = None
    error: str | None = None


@dataclass(frozen=True, slots=True)
class ApiKey:
    id: UUID
    name: str
    key_hash: str
    key_prefix: str
    created_at: datetime
    last_used_at: datetime | None = None
    revoked_at: datetime | None = None


@dataclass(frozen=True, slots=True)
class IdempotencyKey:
    api_key_id: UUID
    key: str
    request_hash: str
    job_id: UUID
    created_at: datetime
