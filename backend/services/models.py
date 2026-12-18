"""Models that services take and return, and the camelCase base they share."""

from datetime import datetime
from typing import (
    Annotated,
    Any,
    Literal,
)

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Field,
)
from pydantic.alias_generators import to_camel

WALL_CLOCK_CAP_SECONDS = 30


class CamelModel(BaseModel):
    """A model whose JSON uses camelCase names for its snake_case attributes.

    The API and exercise.json use camelCase; subclasses accept either spelling and
    always write camelCase.
    """

    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
    )


class Account(BaseModel):
    """A signed-in user, as services hand them to the API.

    Attributes:
        id: The user's id.
        email: Sign-in address, in lowercase.
    """

    model_config = ConfigDict(frozen=True)

    id: int
    email: str


class SignedIn(BaseModel):
    """The result of signing up or in: the account and its new session token.

    Attributes:
        account: The signed-in user.
        token: The session token for the cookie. Only its hash is stored.
    """

    account: Account
    token: str


TOPICS = frozenset(
    {
        "dictionaries",
        "grouping",
        "sorting",
        "intervals",
        "sliding-window",
        "queues",
        "simulation",
        "strings",
        "math",
        "stack",
        "recursion",
        "binary-search",
        "dynamic-programming",
        "backtracking",
        "greedy",
        "matrix",
        "bit-manipulation",
        "parsing",
        "trees",
        "graphs",
        "two-pointers",
        "prefix-sums",
        "linked-lists",
        "heaps",
        "tries",
        "union-find",
        "topological-sort",
        "shortest-paths",
        "design",
    }
)

Pattern = Literal[
    "arrays-hashing",
    "two-pointers",
    "sliding-window",
    "stack",
    "binary-search",
    "linked-lists",
    "trees",
    "tries",
    "heaps",
    "backtracking",
    "graphs",
    "advanced-graphs",
    "dp-1d",
    "dp-2d",
    "greedy",
    "intervals",
    "math-geometry",
    "bit-manipulation",
]
Difficulty = Literal["easy", "medium", "hard"]
CompareMode = Literal["exact", "unordered"]
Kind = Literal["run", "submit"]


def _check_topic(value: str) -> str:
    """Reject a topic that is not in the fixed list.

    Args:
        value: The topic to check.

    Returns:
        The topic, unchanged.

    Raises:
        ValueError: If the topic is not in ``TOPICS``.
    """
    if value not in TOPICS:
        raise ValueError(f"unknown topic {value!r}")
    return value


Topic = Annotated[str, AfterValidator(_check_topic)]


class Example(CamelModel):
    """A worked example shown under the prompt.

    Attributes:
        input: The call, as Python source.
        output: The result, as Python source.
        explanation: Optional note on why.
    """

    input: str
    output: str
    explanation: str | None


class Source(CamelModel):
    """Where an imported exercise comes from.

    Attributes:
        name: Source name.
        url: Source link.
        license: License name.
        original_source: The exercise's own original source, if any.
        original_source_url: Link to the original source, if any.
    """

    name: str
    url: str
    license: str
    original_source: str | None
    original_source_url: str | None


class ExerciseMeta(CamelModel):
    """The contents of ``exercise.json``.

    Attributes:
        slug: Unique id, equal to the folder name.
        title: Display title.
        difficulty: easy, medium or hard.
        topics: Topics from ``TOPICS``.
        pattern: Pattern category, optional until v3.
        entrypoint: The default function the cases call.
        exports: Every top-level name the cases use.
        support: Shared helper modules.
        constraints: Constraint lines for the prompt.
        examples: Worked examples.
        compare: Default comparison mode.
        time_limit_ms: Per-case time limit.
        order: Library ordering.
        source: Attribution, or None for original exercises.
    """

    model_config = ConfigDict(extra="forbid")

    slug: str
    title: str
    difficulty: Difficulty
    topics: list[Topic] = Field(min_length=1)
    pattern: Pattern | None = None
    entrypoint: str
    exports: list[str] = Field(min_length=1)
    support: list[str] = []
    constraints: list[str]
    examples: list[Example]
    compare: CompareMode
    time_limit_ms: int = Field(
        gt=0,
        le=10_000,
    )
    order: int
    source: Source | None


class ExpectedError(CamelModel):
    """The exception a case expects.

    Attributes:
        type: Exception class name.
        message: Expected ``args[0]``, or None to accept any.
    """

    model_config = ConfigDict(extra="forbid")

    type: str
    message: str | None


class ValueCase(CamelModel):
    """A case that expects a return value.

    Attributes:
        args: Arguments in signature order.
        expected: The expected result.
        function: Exported function to call instead of the entrypoint.
        compare: Overrides the exercise's comparison mode.
    """

    model_config = ConfigDict(extra="forbid")

    args: dict[str, Any]
    expected: Any
    function: str | None = None
    compare: CompareMode | None = None


class ExceptionCase(CamelModel):
    """A case that expects a raised exception.

    Attributes:
        args: Arguments in signature order.
        error: The expected exception.
        function: Exported function to call instead of the entrypoint.
        compare: Overrides the exercise's comparison mode.
    """

    model_config = ConfigDict(extra="forbid")

    args: dict[str, Any]
    error: ExpectedError
    function: str | None = None
    compare: CompareMode | None = None


Case = ValueCase | ExceptionCase


class Exercise(BaseModel):
    """A loaded exercise folder.

    Attributes:
        meta: The parsed ``exercise.json``.
        prompt: The problem statement in Markdown.
        starter: Starter code for the editor.
        solution: The reference solution.
        samples: Visible cases.
        hidden: Hidden cases.
    """

    model_config = ConfigDict(frozen=True)

    meta: ExerciseMeta
    prompt: str
    starter: str
    solution: str
    samples: list[ValueCase]
    hidden: list[Case]

    def cases(self, kind: Kind) -> list[Case]:
        """List the cases a Run or Submit checks.

        Args:
            kind: ``run`` checks the samples; ``submit`` adds the hidden cases.

        Returns:
            The samples, then the hidden cases for a submit.
        """
        cases: list[Case] = list(self.samples)
        if kind == "submit":
            cases.extend(self.hidden)
        return cases

    def function_for(self, case: Case) -> str:
        """Name the function a case calls.

        Args:
            case: The case.

        Returns:
            The case's function, or the entrypoint.
        """
        return case.function or self.meta.entrypoint


Verdict = Literal[
    "accepted",
    "wrong_answer",
    "runtime_error",
    "timeout",
    "memory_exceeded",
    "syntax_error",
    "runner_error",
]
CaseStatus = Literal[
    "passed",
    "wrong_answer",
    "runtime_error",
    "timeout",
    "memory_exceeded",
    "not_run",
]


class RunError(CamelModel):
    """An exception raised by user code.

    Attributes:
        type: Exception class name.
        message: ``str(args[0])``.
        line: Line in the user's code, if known.
        traceback: Trimmed traceback text.
    """

    type: str
    message: str
    line: int | None
    traceback: str


class HarnessResult(CamelModel):
    """One case's result as the harness reports it.

    Attributes:
        index: The case's position in the payload.
        status: ``ok``, ``error`` or ``timeout``.
        value: The serialised return value.
        stdout: Captured user output.
        error: The raised exception, if any.
        duration_ms: How long the case took.
        load_failed: Whether the code failed before any case could run.
    """

    index: int
    status: Literal["ok", "error", "timeout"]
    value: Any = None
    stdout: str = ""
    error: RunError | None = None
    duration_ms: Annotated[
        int,
        Field(
            ge=0,
            le=60_000,
        ),
    ]
    load_failed: bool = False


class SandboxOutput(CamelModel):
    """Everything one container run produced.

    Attributes:
        results: The parsed per-case results.
        ended: How the container ended: exited, wall clock kill, OOM kill, or
            unparsable output.
    """

    results: list[HarnessResult]
    ended: Literal["exited", "wall_clock", "oom", "malformed"]


class RunRequest(CamelModel):
    """What the app asks the runner service to run.

    Attributes:
        payload: What the runner reads on stdin.
        wall_clock: Seconds the container may run.
    """

    model_config = ConfigDict(extra="forbid")

    payload: dict[str, Any]
    wall_clock: Annotated[
        float,
        Field(
            gt=0,
            le=WALL_CLOCK_CAP_SECONDS,
        ),
    ]


class RunFailure(CamelModel):
    """Why the runner service could not run a payload; sent with a 503.

    Attributes:
        reason: Why the runner is unavailable, or None when it is only busy.
    """

    reason: str | None


class SampleResult(CamelModel):
    """The judged result of one sample case, as shown to the user.

    Attributes:
        index: The case's position.
        status: The case's outcome.
        function: The function the case called.
        args: The case's arguments.
        expected: The expected value of a value case.
        expected_error: The expected exception of an exception case.
        actual: The returned value.
        error: The raised exception, if any.
        stdout: Captured user output.
        duration_ms: How long the case took.
    """

    index: int
    status: CaseStatus
    function: str
    args: dict[str, Any]
    expected: Any = None
    expected_error: ExpectedError | None = None
    actual: Any = None
    error: RunError | None = None
    stdout: str = ""
    duration_ms: int | None = None


class HiddenSummary(CamelModel):
    """What a Submit reveals about the hidden cases: counts only.

    Attributes:
        total: Hidden cases sent.
        passed: Cases that passed.
        failed: Wrong answers.
        errors: Runtime errors and memory kills.
        timeouts: Timeouts.
        not_run: Cases that never ran.
        first_failure: 1-based ordinal of the first failing hidden case.
    """

    total: int
    passed: int
    failed: int
    errors: int
    timeouts: int
    not_run: int
    first_failure: int | None


class SyntaxErrorInfo(CamelModel):
    """Where the code failed to parse.

    Attributes:
        message: The parser's message.
        line: Line number, if known.
        column: Column, if known.
    """

    message: str
    line: int | None
    column: int | None


class JudgeOutcome(BaseModel):
    """The judged result of a Run or Submit.

    Attributes:
        verdict: The overall verdict.
        passed_count: Cases that passed.
        total_count: Cases sent.
        duration_ms: Summed case durations.
        sample_results: Per-sample details.
        hidden_summary: Hidden counts for a submit, else None.
        syntax_error: Set only for a syntax error.
    """

    verdict: Verdict
    passed_count: int
    total_count: int
    duration_ms: int
    sample_results: list[SampleResult]
    hidden_summary: HiddenSummary | None
    syntax_error: SyntaxErrorInfo | None


class RunnerStatus(CamelModel):
    """Whether the code runner can run code.

    Attributes:
        available: True when Docker answers and the runner image exists.
        reason: Why it is unavailable, or None when it is available.
    """

    available: bool
    reason: str | None


ExerciseStatus = Literal["solved", "attempted", "not_started"]


class AttemptSummary(CamelModel):
    """One attempt as listed in the history.

    Attributes:
        id: The attempt's id, which is also the order they were made in.
        slug: The exercise's slug.
        title: The exercise's title.
        difficulty: The exercise's difficulty.
        kind: ``run`` or ``submit``.
        verdict: The judge's overall result.
        passed_count: Cases that passed.
        total_count: Cases sent to the runner, including any not run.
        duration_ms: How long the cases ran for.
        created_at: When the attempt was saved.
    """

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


class AttemptDetail(AttemptSummary):
    """One attempt with the code and the results.

    Attributes:
        code: The code that was judged.
        sample_results: Per-case sample details.
        hidden_summary: Counts for the hidden cases, or None for a run.
        syntax_error: Where the code failed to parse, for a ``syntax_error``
            verdict. Recomputed when an attempt is read, never stored.
    """

    code: str
    sample_results: list[SampleResult]
    hidden_summary: HiddenSummary | None
    syntax_error: SyntaxErrorInfo | None


class AttemptPage(CamelModel):
    """A page of the history, newest first.

    Attributes:
        items: The attempts on this page.
        next_before: Pass as ``before`` for the next page, or None on the last page.
    """

    items: list[AttemptSummary]
    next_before: int | None
