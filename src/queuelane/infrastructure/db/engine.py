"""database engine and session factory setup"""

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import Session, sessionmaker

from queuelane.config import Settings


def create_engine_from_settings(settings: Settings) -> Engine:
    """build the connection pool for the configured database"""

    return create_engine(
        settings.database_url,
        pool_size=5,
        max_overflow=5,
        pool_pre_ping=True,
        pool_recycle=1800,
        connect_args={
            "connect_timeout": 3,
            "options": "-c statement_timeout=10000",
        },
    )


def create_session_factory(engine: Engine) -> sessionmaker[Session]:
    """build the session factory used by api requests and workers"""

    return sessionmaker(bind=engine, expire_on_commit=False)
