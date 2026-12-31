"""shared fastapi dependencies"""

from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session, sessionmaker


def get_db_session(request: Request) -> Iterator[Session]:
    """open one database session per request and close it afterwards"""

    session_factory: sessionmaker[Session] = request.app.state.session_factory
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


def check_database(session: Annotated[Session, Depends(get_db_session)]) -> bool:
    """return whether the database answers a simple query"""

    try:
        session.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True
