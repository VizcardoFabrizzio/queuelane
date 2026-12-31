"""database dependency tests"""

from collections.abc import Iterator
from types import SimpleNamespace
from typing import cast

import pytest
from fastapi import Request
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from queuelane.infrastructure.api.dependencies import check_database, get_db_session

pytestmark = pytest.mark.unit


class FakeSession:
    def __init__(self, error: SQLAlchemyError | None = None) -> None:
        self.error = error
        self.closed = False

    def execute(self, statement: object) -> None:
        _ = statement
        if self.error is not None:
            raise self.error

    def close(self) -> None:
        self.closed = True


def test_get_db_session_closes_session() -> None:
    session = FakeSession()
    request = cast(
        Request,
        SimpleNamespace(
            app=SimpleNamespace(state=SimpleNamespace(session_factory=lambda: session))
        ),
    )

    dependency = cast(Iterator[Session], get_db_session(request))
    assert next(dependency) is session
    with pytest.raises(StopIteration):
        next(dependency)

    assert session.closed is True


def test_check_database_returns_true_when_query_succeeds() -> None:
    session = FakeSession()

    assert check_database(session=cast(Session, session)) is True


def test_check_database_returns_false_when_query_fails() -> None:
    session = FakeSession(error=SQLAlchemyError("database unavailable"))

    assert check_database(session=cast(Session, session)) is False
