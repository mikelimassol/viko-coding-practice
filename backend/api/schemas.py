"""Pydantic request and response schemas for the HTTP API."""

from typing import Literal

from services.models import CamelModel


class HealthResponse(CamelModel):
    """Report that the API and its database are up."""

    status: Literal["ok"]
