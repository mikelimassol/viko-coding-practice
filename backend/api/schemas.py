"""Pydantic request and response schemas for the HTTP API."""

from datetime import datetime
from typing import (
    Annotated,
    Literal,
)

from pydantic import (
    AfterValidator,
    Field,
    StringConstraints,
)

from services.auth import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
)
from services.judge import MAX_CODE_BYTES
from services.models import (
    CamelModel,
    Difficulty,
    Example,
    ExerciseStatus,
    HiddenSummary,
    Kind,
    Pattern,
    SampleCase,
    SampleResult,
    Source,
    SyntaxErrorInfo,
    Verdict,
)

# Four hours.
MAX_TIME_LIMIT_SECONDS = 4 * 60 * 60


def _check_code(value: str) -> str:
    """Reject code that is not valid Unicode or is over the size limit.

    Args:
        value: The code.

    Returns:
        The code, unchanged.

    Raises:
        ValueError: If it holds a lone surrogate, which neither UTF-8 nor PostgreSQL
            can store, or is longer than ``MAX_CODE_BYTES`` bytes in UTF-8.
    """
    try:
        size = len(value.encode(encoding="utf-8"))
    except UnicodeEncodeError:
        raise ValueError("code is not valid Unicode") from None
    if size > MAX_CODE_BYTES:
        raise ValueError(f"code is over {MAX_CODE_BYTES} bytes")
    return value


Code = Annotated[str, AfterValidator(_check_code)]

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


class ExerciseSummaryResponse(CamelModel):
    """One exercise in the library list."""

    slug: str
    title: str
    difficulty: Difficulty
    topics: list[str]
    pattern: Pattern
    favourite: bool
    status: ExerciseStatus
    best_time_seconds: int | None


class ExerciseListResponse(CamelModel):
    """The exercises that match the filters."""

    items: list[ExerciseSummaryResponse]


class ExerciseDetailResponse(ExerciseSummaryResponse):
    """An exercise with everything the workspace shows, and no hidden cases."""

    prompt: str
    examples: list[Example]
    constraints: list[str]
    entrypoint: str
    starter: str
    samples: list[SampleCase]
    draft: str | None
    source: Source | None
    time_limit_ms: int


class CodeRequest(CamelModel):
    """Code to save or judge."""

    code: Code


class SolutionResponse(CamelModel):
    """The reference solution, and how it works."""

    code: str
    explanation: str | None


class AttemptSummaryResponse(CamelModel):
    """One attempt in the history."""

    id: int
    slug: str
    title: str
    difficulty: Difficulty
    kind: Kind
    verdict: Verdict
    passed_count: int
    total_count: int
    duration_ms: int
    created_at: datetime


class AttemptListResponse(CamelModel):
    """A page of the history, newest first."""

    items: list[AttemptSummaryResponse]
    next_before: int | None


class AttemptDetailResponse(AttemptSummaryResponse):
    """One attempt with its code and results."""

    code: str
    sample_results: list[SampleResult]
    hidden_summary: HiddenSummary | None
    syntax_error: SyntaxErrorInfo | None
    timed_seconds: int | None


class ProgressResponse(CamelModel):
    """A summary of what the user has solved."""

    solved_by_difficulty: dict[Difficulty, int]
    total_by_difficulty: dict[Difficulty, int]
    submits: int
    streak_days: int


class TimedRunRequest(CamelModel):
    """The limit for a new timed test."""

    time_limit_seconds: int = Field(
        ge=1,
        le=MAX_TIME_LIMIT_SECONDS,
    )


class TimedRunResponse(CamelModel):
    """A timed test that is still running."""

    slug: str
    title: str
    time_limit_seconds: int
    remaining_ms: int


class CurrentTimedRunResponse(CamelModel):
    """The open timed test, if there is one."""

    timed_run: TimedRunResponse | None


class RunnerStatusResponse(CamelModel):
    """Whether Run and Submit can work."""

    available: bool
    reason: str | None
