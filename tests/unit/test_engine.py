"""database engine and session factory tests"""

import pytest

from queuelane.config import Settings
from queuelane.infrastructure.db.engine import create_engine_from_settings, create_session_factory

pytestmark = pytest.mark.unit


def test_engine_uses_database_settings() -> None:
    settings = Settings(_env_file=None)
    engine = create_engine_from_settings(settings)

    try:
        assert engine.url.render_as_string(hide_password=False) == settings.database_url
        assert engine.pool.size() == 5
    finally:
        engine.dispose()


def test_session_factory_creates_sessions() -> None:
    engine = create_engine_from_settings(Settings(_env_file=None))

    try:
        factory = create_session_factory(engine)
        with factory() as session:
            assert session.bind is engine
    finally:
        engine.dispose()
