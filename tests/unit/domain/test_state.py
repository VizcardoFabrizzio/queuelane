"""job state machine tests"""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from uuid import UUID

import pytest

from queuelane.domain.entities import Job, JobStatus, JobType, QueueName
from queuelane.domain.errors import InvalidStateTransition
from queuelane.domain.state import can_transition, transition_job

pytestmark = pytest.mark.unit

NOW = datetime(2027, 1, 1, 12, 0, tzinfo=UTC)
LATER = NOW + timedelta(minutes=5)


def make_job(**changes: object) -> Job:
    job = Job(
        id=UUID("00000000-0000-0000-0000-000000000010"),
        type=JobType.ECHO,
        queue=QueueName.DEFAULT,
        status=JobStatus.QUEUED,
        payload={"message": "hello"},
        max_retries=3,
        attempts=0,
        timeout_seconds=30,
        created_by_key_id=UUID("00000000-0000-0000-0000-000000000001"),
        created_at=NOW,
        updated_at=NOW,
    )
    return replace(job, **changes)


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (JobStatus.QUEUED, JobStatus.RUNNING),
        (JobStatus.QUEUED, JobStatus.CANCELLED),
        (JobStatus.RUNNING, JobStatus.COMPLETED),
        (JobStatus.RUNNING, JobStatus.QUEUED),
        (JobStatus.RUNNING, JobStatus.DEAD_LETTER),
        (JobStatus.DEAD_LETTER, JobStatus.QUEUED),
    ],
)
def test_allowed_transitions(current: JobStatus, target: JobStatus) -> None:
    assert can_transition(current, target) is True


@pytest.mark.parametrize(
    ("current", "target"),
    [
        (JobStatus.QUEUED, JobStatus.COMPLETED),
        (JobStatus.RUNNING, JobStatus.CANCELLED),
        (JobStatus.COMPLETED, JobStatus.QUEUED),
        (JobStatus.CANCELLED, JobStatus.RUNNING),
        (JobStatus.DEAD_LETTER, JobStatus.CANCELLED),
    ],
)
def test_disallowed_transitions(current: JobStatus, target: JobStatus) -> None:
    assert can_transition(current, target) is False


def test_queued_to_running_increments_attempts_and_sets_started_at() -> None:
    job = make_job()

    updated = transition_job(job, JobStatus.RUNNING, at=LATER)

    assert updated.status is JobStatus.RUNNING
    assert updated.attempts == 1
    assert updated.started_at == LATER
    assert updated.updated_at == LATER
    assert job.status is JobStatus.QUEUED
    assert job.attempts == 0


def test_queued_to_running_keeps_first_started_at() -> None:
    job = make_job(attempts=1, started_at=NOW)

    updated = transition_job(job, JobStatus.RUNNING, at=LATER)

    assert updated.attempts == 2
    assert updated.started_at == NOW


def test_queued_to_cancelled_sets_finished_at() -> None:
    job = make_job(celery_task_id="task-1")

    updated = transition_job(job, JobStatus.CANCELLED, at=LATER)

    assert updated.status is JobStatus.CANCELLED
    assert updated.finished_at == LATER
    assert updated.updated_at == LATER
    assert updated.celery_task_id == "task-1"


def test_running_to_completed_stores_result_and_clears_error() -> None:
    job = make_job(
        status=JobStatus.RUNNING,
        attempts=1,
        started_at=NOW,
        last_error="old error",
    )

    updated = transition_job(
        job,
        JobStatus.COMPLETED,
        at=LATER,
        result={"message": "hello"},
    )

    assert updated.status is JobStatus.COMPLETED
    assert updated.result == {"message": "hello"}
    assert updated.last_error is None
    assert updated.finished_at == LATER
    assert updated.updated_at == LATER


def test_running_to_completed_without_result_uses_empty_mapping() -> None:
    job = make_job(status=JobStatus.RUNNING, attempts=1)

    updated = transition_job(job, JobStatus.COMPLETED, at=LATER)

    assert updated.result == {}


def test_running_to_queued_records_error_and_clears_task_id() -> None:
    job = make_job(
        status=JobStatus.RUNNING,
        attempts=1,
        started_at=NOW,
        celery_task_id="task-1",
    )

    updated = transition_job(job, JobStatus.QUEUED, at=LATER, error="temporary failure")

    assert updated.status is JobStatus.QUEUED
    assert updated.attempts == 1
    assert updated.started_at == NOW
    assert updated.last_error == "temporary failure"
    assert updated.celery_task_id is None
    assert updated.updated_at == LATER


def test_running_to_dead_letter_sets_error_and_finished_at() -> None:
    job = make_job(status=JobStatus.RUNNING, attempts=3)

    updated = transition_job(job, JobStatus.DEAD_LETTER, at=LATER, error="fatal failure")

    assert updated.status is JobStatus.DEAD_LETTER
    assert updated.last_error == "fatal failure"
    assert updated.finished_at == LATER
    assert updated.updated_at == LATER


def test_dead_letter_to_queued_resets_attempts_and_timestamps() -> None:
    job = make_job(
        status=JobStatus.DEAD_LETTER,
        attempts=4,
        last_error="fatal failure",
        started_at=NOW,
        finished_at=NOW,
        celery_task_id="task-old",
    )

    updated = transition_job(job, JobStatus.QUEUED, at=LATER)

    assert updated.status is JobStatus.QUEUED
    assert updated.attempts == 0
    assert updated.last_error is None
    assert updated.started_at is None
    assert updated.finished_at is None
    assert updated.celery_task_id is None
    assert updated.updated_at == LATER


def test_invalid_transition_is_rejected_without_mutating_job() -> None:
    job = make_job(status=JobStatus.COMPLETED, finished_at=NOW)

    with pytest.raises(InvalidStateTransition):
        transition_job(job, JobStatus.QUEUED, at=LATER)

    assert job.status is JobStatus.COMPLETED
