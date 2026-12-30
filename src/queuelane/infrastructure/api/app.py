"""FastAPI application factory."""

from fastapi import FastAPI

from queuelane import __version__
from queuelane.config import Settings, get_settings
from queuelane.infrastructure.api.routes.health import router as health_router
from queuelane.logging import configure_logging


def create_app(settings: Settings | None = None) -> FastAPI:
    """Build the FastAPI application with the given settings."""

    resolved_settings = settings or get_settings()
    configure_logging(resolved_settings.log_level)

    docs_enabled = resolved_settings.enable_docs
    app = FastAPI(
        title="Queuelane",
        version=__version__,
        description="Async job queue platform API.",
        docs_url="/docs" if docs_enabled else None,
        redoc_url=None,
        openapi_url="/openapi.json" if docs_enabled else None,
    )
    app.state.settings = resolved_settings
    app.include_router(health_router)
    return app
