"""domain port definitions tests"""

import pytest

from queuelane.domain.entities import JobStatus, JobType, QueueName
from queuelane.domain.ports import JobFilters

pytestmark = pytest.mark.unit


def test_job_filters_defaults() -> None:
    filters = JobFilters()

    assert filters.status is None
    assert filters.type is None
    assert filters.queue is None
    assert filters.limit == 20
    assert filters.offset == 0


def test_job_filters_keep_explicit_values() -> None:
    filters = JobFilters(
        status=JobStatus.RUNNING,
        type=JobType.WEBHOOK,
        queue=QueueName.LOW,
        limit=50,
        offset=10,
    )

    assert filters.status is JobStatus.RUNNING
    assert filters.type is JobType.WEBHOOK
    assert filters.queue is QueueName.LOW
    assert filters.limit == 50
    assert filters.offset == 10
