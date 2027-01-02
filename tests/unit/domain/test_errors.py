"""domain error hierarchy tests"""

import pytest

from queuelane.domain.errors import DomainError, InvalidStateTransition, JobNotFound

pytestmark = pytest.mark.unit


def test_domain_errors_share_base() -> None:
    assert issubclass(JobNotFound, DomainError)
    assert issubclass(InvalidStateTransition, DomainError)
