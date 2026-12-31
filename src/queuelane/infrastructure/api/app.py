"""fastapi application setup"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI

from queuelane import __version__
from queuelane.config import Settings, get_settings
from queuelane.infrastructure.api.routes.health import router as health_router
from queuelane.infrastructure.db.engine import create_engine_from_settings, create_session_factory
from queuelane.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """build the fastapi application with the given settings"""

    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings.log_level)

    engine = create_engine_from_settings(resolved_settings)
    session_factory = create_session_factory(engine)

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            engine.dispose()

    docs_enabled = resolved_settings.enable_docs
    app = FastAPI(
        title="Queuelane",
        version=__version__,
        description="Async job queue platform API.",
        docs_url="/docs" if docs_enabled else None,
        redoc_url=None,
        openapi_url="/openapi.json" if docs_enabled else None,
        lifespan=lifespan,
    )
    app.state.settings = resolved_settings
    app.state.session_factory = session_factory
    app.include_router(health_router)
    return app
