"""Pydantic request and response schemas for the HTTP API."""

from typing import (
    Annotated,
    Literal,
)

from pydantic import (
    Field,
    StringConstraints,
)

from services.auth import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
)
from services.models import CamelModel

Email = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        max_length=320,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    ),
]


class HealthResponse(CamelModel):
    """Report that the API and its database are up."""

    status: Literal["ok"]


class AuthStatusResponse(CamelModel):
    """Whether a new account may be created."""

    signup_open: bool


class SignUpRequest(CamelModel):
    """The details for a new account."""

    email: Email
    password: str = Field(
        min_length=MIN_PASSWORD_LENGTH,
        max_length=MAX_PASSWORD_LENGTH,
    )


class SignInRequest(CamelModel):
    """An email and password to check."""

    email: str = Field(max_length=320)
    password: str = Field(
        min_length=1,
        max_length=MAX_PASSWORD_LENGTH,
    )


class AccountResponse(CamelModel):
    """The signed-in user."""

    id: int
    email: str
