from __future__ import annotations

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str = Field(..., examples=["validation_error"])
    message: str = Field(..., examples=["Request body failed validation."])
    field: str | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail


class HealthResponse(BaseModel):
    status: str = Field(..., examples=["ok"])
    service: str
    version: str
    timestamp: str = Field(..., description="ISO-8601 UTC timestamp")
    features: dict[str, bool] = Field(
        default_factory=dict,
        description="Which optional subsystems are available on this deployment.",
    )