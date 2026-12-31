"""health and readiness endpoints"""

from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel

from queuelane.infrastructure.api.dependencies import check_database

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: Literal["ok"] = "ok"


class ReadyChecks(BaseModel):
    database: Literal["ok", "error"]


class ReadyResponse(BaseModel):
    status: Literal["ok", "degraded"]
    checks: ReadyChecks


@router.get("/health", response_model=HealthResponse, summary="Liveness probe")
def health() -> HealthResponse:
    return HealthResponse()


@router.get(
    "/ready",
    response_model=ReadyResponse,
    responses={status.HTTP_503_SERVICE_UNAVAILABLE: {"model": ReadyResponse}},
    summary="Readiness probe",
)
def ready(
    response: Response,
    database_ok: Annotated[bool, Depends(check_database)],
) -> ReadyResponse:
    if not database_ok:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return ReadyResponse(status="degraded", checks=ReadyChecks(database="error"))
    return ReadyResponse(status="ok", checks=ReadyChecks(database="ok"))
