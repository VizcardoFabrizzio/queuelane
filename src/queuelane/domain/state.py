"""job state machine and pure transitions"""

from dataclasses import replace
from datetime import datetime

from queuelane.domain.entities import Job, JobStatus
from queuelane.domain.errors import InvalidStateTransition

ALLOWED_TRANSITIONS: dict[JobStatus, frozenset[JobStatus]] = {
    JobStatus.QUEUED: frozenset({JobStatus.RUNNING, JobStatus.CANCELLED}),
    JobStatus.RUNNING: frozenset({JobStatus.COMPLETED, JobStatus.QUEUED, JobStatus.DEAD_LETTER}),
    JobStatus.DEAD_LETTER: frozenset({JobStatus.QUEUED}),
    JobStatus.COMPLETED: frozenset(),
    JobStatus.CANCELLED: frozenset(),
}


def can_transition(current: JobStatus, target: JobStatus) -> bool:
    """return whether a job can move from current to target"""

    return target in ALLOWED_TRANSITIONS[current]


def transition_job(
    job: Job,
    target: JobStatus,
    *,
    at: datetime,
    result: dict[str, object] | None = None,
    error: str | None = None,
) -> Job:
    """return a new job with the target state applied"""

    if job.status is JobStatus.QUEUED and target is JobStatus.RUNNING:
        return replace(
            job,
            status=target,
            attempts=job.attempts + 1,
            started_at=job.started_at or at,
            updated_at=at,
        )
    if job.status is JobStatus.QUEUED and target is JobStatus.CANCELLED:
        return replace(job, status=target, finished_at=at, updated_at=at)
    if job.status is JobStatus.RUNNING and target is JobStatus.COMPLETED:
        return replace(
            job,
            status=target,
            result=result if result is not None else {},
            last_error=None,
            finished_at=at,
            updated_at=at,
        )
    if job.status is JobStatus.RUNNING and target is JobStatus.QUEUED:
        return replace(
            job,
            status=target,
            last_error=error,
            celery_task_id=None,
            updated_at=at,
        )
    if job.status is JobStatus.RUNNING and target is JobStatus.DEAD_LETTER:
        return replace(
            job,
            status=target,
            last_error=error,
            finished_at=at,
            updated_at=at,
        )
    if job.status is JobStatus.DEAD_LETTER and target is JobStatus.QUEUED:
        return replace(
            job,
            status=target,
            attempts=0,
            last_error=None,
            started_at=None,
            finished_at=None,
            celery_task_id=None,
            updated_at=at,
        )

    raise InvalidStateTransition(f"cannot transition job from {job.status.value} to {target.value}")
