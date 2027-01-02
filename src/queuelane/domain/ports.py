"""ports implemented by infrastructure adapters"""

from dataclasses import dataclass
from datetime import datetime
from typing import Protocol
from uuid import UUID

from queuelane.domain.entities import (
    IdempotencyKey,
    Job,
    JobAttempt,
    JobStatus,
    JobType,
    QueueName,
)


@dataclass(frozen=True, slots=True)
class JobFilters:
    status: JobStatus | None = None
    type: JobType | None = None
    queue: QueueName | None = None
    limit: int = 20
    offset: int = 0


class Clock(Protocol):
    def now(self) -> datetime: ...


class JobRepository(Protocol):
    def add(self, job: Job) -> None: ...

    def get(self, job_id: UUID) -> Job | None: ...

    def list_jobs(self, filters: JobFilters) -> tuple[list[Job], int]: ...

    def list_attempts(self, job_id: UUID) -> list[JobAttempt]: ...

    def cancel(self, job_id: UUID, at: datetime) -> Job | None: ...

    def retry(self, job_id: UUID, at: datetime) -> Job | None: ...

    def set_celery_task_id(self, job_id: UUID, task_id: str) -> None: ...

    def get_idempotency(self, api_key_id: UUID, key: str) -> IdempotencyKey | None: ...

    def add_with_idempotency(self, job: Job, idempotency_key: IdempotencyKey) -> None: ...

    def queue_stats(self) -> dict[QueueName, dict[JobStatus, int]]: ...


class TaskQueue(Protocol):
    def enqueue(self, job: Job) -> str: ...

    def revoke(self, task_id: str) -> None: ...


class RateLimiter(Protocol):
    def allow(self, key_id: str) -> bool: ...
