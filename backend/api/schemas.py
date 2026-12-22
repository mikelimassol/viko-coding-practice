"""Pydantic request and response schemas for the HTTP API."""

from datetime import datetime
from typing import (
    Annotated,
    Literal,
    Self,
)

from pydantic import (
    AfterValidator,
    Field,
    StringConstraints,
    model_validator,
)

from services.auth import (
    MAX_PASSWORD_LENGTH,
    MIN_PASSWORD_LENGTH,
)
from services.judge import MAX_CODE_BYTES
from services.models import (
    CamelModel,
    Difficulty,
    DryRun,
    Example,
    ExerciseStatus,
    HiddenSummary,
    Kind,
    Pattern,
    SampleCase,
    SampleResult,
    Source,
    SyntaxErrorInfo,
    TutorAction,
    TutorRole,
    Verdict,
)

# Four hours.
MAX_TIME_LIMIT_SECONDS = 4 * 60 * 60


# The longest chat message to the tutor.
MAX_MESSAGE_LENGTH = 4000


def _utf8_size(
    value: str,
    what: str,
) -> int:
    """Measure text in UTF-8, rejecting a lone surrogate.

    Args:
        value: The text.
        what: What the text is, for the error message.

    Returns:
        Its size in bytes.

    Raises:
        ValueError: If it holds a lone surrogate, which neither UTF-8 nor PostgreSQL
            can store.
    """
    try:
        return len(value.encode(encoding="utf-8"))
    except UnicodeEncodeError:
        raise ValueError(f"{what} is not valid Unicode") from None


def _check_code(value: str) -> str:
    """Reject code that is not valid Unicode or is over the size limit.

    Args:
        value: The code.

    Returns:
        The code, unchanged.

    Raises:
        ValueError: If it is not valid Unicode, or is longer than ``MAX_CODE_BYTES``
            bytes in UTF-8.
    """
    size = _utf8_size(
        value=value,
        what="code",
    )
    if size > MAX_CODE_BYTES:
        raise ValueError(f"code is over {MAX_CODE_BYTES} bytes")
    return value


def _check_message(value: str) -> str:
    """Reject a message that is not valid Unicode.

    Args:
        value: The message.

    Returns:
        The message, unchanged.

    Raises:
        ValueError: If it is not valid Unicode.
    """
    _utf8_size(
        value=value,
        what="message",
    )
    return value


Code = Annotated[str, AfterValidator(_check_code)]

Message = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=MAX_MESSAGE_LENGTH,
    ),
    AfterValidator(_check_message),
]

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
    explanation: str
    dry_runs: list[DryRun]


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


class TutorStatusResponse(CamelModel):
    """Whether the AI tutor is configured."""

    enabled: bool


class TutorRequest(CodeRequest):
    """What the user wants from the tutor, with the code in the editor."""

    action: TutorAction
    message: Message | None = None

    @model_validator(mode="after")
    def _check_message(self) -> Self:
        """Tie the message to the chat, the only action the user writes for.

        Returns:
            The request, unchanged.

        Raises:
            ValueError: If a chat has no message, or another action has one.
        """
        if (self.action == "chat") != (self.message is not None):
            raise ValueError("a chat needs a message, and no other action takes one")
        return self


class TutorMessageResponse(CamelModel):
    """One message of the tutor conversation."""

    id: int
    role: TutorRole
    action: TutorAction
    content: str
    created_at: datetime


class TutorMessagesResponse(CamelModel):
    """Messages of the tutor conversation, oldest first."""

    items: list[TutorMessageResponse]


class CourseExerciseResponse(CamelModel):
    """One exercise of the course, with the user's status."""

    slug: str
    title: str
    difficulty: Difficulty
    status: ExerciseStatus


class CourseChapterResponse(CamelModel):
    """One chapter of the course: its lesson, exercises and progress."""

    pattern: Pattern
    title: str
    lesson: str
    exercises: list[CourseExerciseResponse]
    solved: int


class CourseResponse(CamelModel):
    """The essentials course, with the next exercise to do."""

    chapters: list[CourseChapterResponse]
    next: CourseExerciseResponse | None
