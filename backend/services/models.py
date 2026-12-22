"""Models that services take and return, and the camelCase base they share."""

from datetime import datetime
from typing import (
    Annotated,
    Any,
    Literal,
    Self,
    TypedDict,
)

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    Discriminator,
    Field,
    SerializerFunctionWrapHandler,
    Tag,
    model_serializer,
    model_validator,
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
ExerciseStatus = Literal["solved", "attempted", "not_started"]
SupportName = Literal["linked_list", "tree"]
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
        pattern: Pattern category.
        entrypoint: The default function the cases call.
        exports: Every top-level name the cases use.
        support: Modules of ``exercises/_support/`` that the code can use.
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
    pattern: Pattern
    entrypoint: str
    exports: list[str] = Field(min_length=1)
    support: list[SupportName] = []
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


class ScriptStep(CamelModel):
    """One line of a script case.

    Attributes:
        run: A Python expression or statement.
        expected: The expression's expected value. Left out of the JSON when the
            step has none, because ``null`` means that None is expected.
        error: The exception the line must raise, if any.
    """

    model_config = ConfigDict(extra="forbid")

    run: str
    expected: Any = None
    error: ExpectedError | None = None

    @property
    def checks_value(self) -> bool:
        """Whether the step has an expected value."""
        return "expected" in self.model_fields_set

    @model_validator(mode="after")
    def _check_one_expectation(self) -> Self:
        """Reject a step that expects both a value and an exception.

        Returns:
            The step, unchanged.

        Raises:
            ValueError: If both are set.
        """
        if self.checks_value and self.error is not None:
            raise ValueError("a step can't have both expected and error")
        return self

    @model_serializer(mode="wrap")
    def _leave_out_unset(
        self,
        handler: SerializerFunctionWrapHandler,
    ) -> dict[str, Any]:
        """Leave out the expectations the step doesn't have.

        Args:
            handler: Pydantic's own serialiser.

        Returns:
            The step's fields.
        """
        data: dict[str, Any] = handler(self)
        if not self.checks_value:
            data.pop("expected", None)
        if self.error is None:
            data.pop("error", None)
        return data


class ScriptCase(CamelModel):
    """A case that runs lines of Python in order, for class-based exercises.

    Attributes:
        script: The steps.
    """

    model_config = ConfigDict(extra="forbid")

    script: list[ScriptStep] = Field(min_length=1)


def _case_kind(case: Any) -> str:
    """Name the kind of a case, so that an error is about that kind only.

    Args:
        case: The case as JSON data, or already a model.

    Returns:
        ``script``, ``exception`` or ``value``.
    """
    for field, kind in (("script", "script"), ("error", "exception")):
        if field in case if isinstance(case, dict) else hasattr(case, field):
            return kind
    return "value"


SampleCase = Annotated[
    Annotated[ValueCase, Tag("value")] | Annotated[ScriptCase, Tag("script")],
    Discriminator(_case_kind),
]
Case = Annotated[
    Annotated[ValueCase, Tag("value")]
    | Annotated[ExceptionCase, Tag("exception")]
    | Annotated[ScriptCase, Tag("script")],
    Discriminator(_case_kind),
]


DryRunTone = Literal["plain", "grey", "blue", "green", "red", "amber"]


class _DryRunModel(CamelModel):
    """A part of ``dry_run.json``, which holds no other fields."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
    )


class DryRunCell(_DryRunModel):
    """One box, or one coloured word.

    Attributes:
        text: What it says.
        tone: Its colour.
        strike: Whether it is crossed out.
        note: Small words under the box.
    """

    text: str
    tone: DryRunTone = "plain"
    strike: bool = False
    note: str = ""


class DryRunRow(_DryRunModel):
    """Boxes side by side.

    Attributes:
        type: Tells the figures apart.
        label: What the row shows.
        cells: The boxes.
        joiner: A sign between the boxes, or nothing.
        result: Words under the row.
    """

    type: Literal["row"]
    label: str
    cells: list[DryRunCell]
    joiner: str = ""
    result: list[DryRunCell] = []


class DryRunGrid(_DryRunModel):
    """Boxes in rows and columns.

    Attributes:
        type: Tells the figures apart.
        label: What the grid shows.
        rows: The boxes, row by row.
    """

    type: Literal["grid"]
    label: str
    rows: list[list[DryRunCell]]


class DryRunTree(_DryRunModel):
    """A binary tree.

    Attributes:
        type: Tells the figures apart.
        label: What the tree shows.
        nodes: The boxes level by level, with null for a missing child.
    """

    type: Literal["tree"]
    label: str
    nodes: list[DryRunCell | None]


class DryRunNode(DryRunCell):
    """A box of a graph.

    Attributes:
        x: Its column, counted in boxes from the left.
        y: Its row, counted in boxes from the top.
    """

    x: float = Field(ge=0, allow_inf_nan=False)
    y: float = Field(ge=0, allow_inf_nan=False)


class DryRunEdge(_DryRunModel):
    """A line between two boxes of a graph.

    Attributes:
        start: The position of the first box in the list of nodes.
        end: The position of the second box.
        label: A word on the line, such as its cost.
        tone: Its colour.
        arrow: Whether it points to the second box.
    """

    start: int = Field(ge=0)
    end: int = Field(ge=0)
    label: str = ""
    tone: DryRunTone = "plain"
    arrow: bool = False


class DryRunGraph(_DryRunModel):
    """Boxes with lines between them.

    Attributes:
        type: Tells the figures apart.
        label: What the graph shows.
        nodes: The boxes.
        edges: The lines.
    """

    type: Literal["graph"]
    label: str
    nodes: list[DryRunNode]
    edges: list[DryRunEdge]

    @model_validator(mode="after")
    def _check_edges(self) -> Self:
        """Check that every line joins two different boxes.

        Returns:
            The graph.

        Raises:
            ValueError: If a line leads to a box that does not exist, or back to the
                box it starts from.
        """
        for edge in self.edges:
            if max(edge.start, edge.end) >= len(self.nodes):
                raise ValueError(f"no node {max(edge.start, edge.end)}")
            if edge.start == edge.end:
                raise ValueError(f"node {edge.start} is joined to itself")
        return self


class DryRunTable(_DryRunModel):
    """A table.

    Attributes:
        type: Tells the figures apart.
        columns: The headings.
        rows: The values, row by row.
    """

    type: Literal["table"]
    columns: list[str]
    rows: list[list[str]]


class DryRunText(_DryRunModel):
    """A paragraph of Markdown, or a line of code.

    Attributes:
        type: Tells the figures apart.
        text: The words or the code.
    """

    type: Literal["text", "code"]
    text: str


class DryRunLegend(_DryRunModel):
    """What the colours mean.

    Attributes:
        type: Tells the figures apart.
        cells: One word or two per colour.
    """

    type: Literal["legend"]
    cells: list[DryRunCell]


DryRunFigure = Annotated[
    DryRunRow
    | DryRunGrid
    | DryRunTree
    | DryRunGraph
    | DryRunTable
    | DryRunText
    | DryRunLegend,
    Field(discriminator="type"),
]


class DryRunSection(_DryRunModel):
    """Figures under a heading.

    Attributes:
        title: The heading.
        code: The lines of the solution that lead to the pictures, if there are any.
        figures: The figures, from top to bottom.
    """

    title: str
    code: str | None = None
    figures: list[DryRunFigure] = Field(min_length=1)


class DryRun(_DryRunModel):
    """How the solution works through one sample case, step by step.

    Attributes:
        sections: The steps.
    """

    sections: list[DryRunSection] = Field(min_length=1)


class Exercise(BaseModel):
    """A loaded exercise folder.

    Attributes:
        meta: The parsed ``exercise.json``.
        prompt: The problem statement in Markdown.
        starter: Starter code for the editor.
        solution: The reference solution.
        explanation: How the solution works, in Markdown.
        dry_runs: The solution drawn step by step, one per sample. Empty
            when the catalog was loaded without them.
        samples: Visible cases.
        hidden: Hidden cases.
        support: The source of each support module, by name.
        favourite: Whether it is an interview favourite.
    """

    model_config = ConfigDict(frozen=True)

    meta: ExerciseMeta
    prompt: str
    starter: str
    solution: str
    explanation: str
    dry_runs: list[DryRun]
    samples: list[SampleCase]
    hidden: list[Case]
    support: dict[str, str]
    favourite: bool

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

    def function_for(self, case: ValueCase | ExceptionCase) -> str:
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


class HarnessStep(CamelModel):
    """One script step's result as the harness reports it.

    Attributes:
        status: ``ok`` or ``error``.
        value: The serialised value of an expression.
        error: The raised exception, if any.
    """

    status: Literal["ok", "error"]
    value: Any = None
    error: RunError | None = None


class HarnessResult(CamelModel):
    """One case's result as the harness reports it.

    Attributes:
        index: The case's position in the payload.
        status: ``ok``, ``error`` or ``timeout``.
        value: The serialised return value.
        steps: The steps of a script that finished, in order.
        stdout: Captured user output.
        error: The raised exception, if any.
        duration_ms: How long the case took.
        load_failed: Whether the code failed before any case could run.
    """

    index: int
    status: Literal["ok", "error", "timeout"]
    value: Any = None
    steps: list[HarnessStep] | None = None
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


class StepResult(ScriptStep):
    """The judged result of one script step, as shown to the user.

    Attributes:
        status: The step's outcome.
        actual: The expression's value.
        raised: The exception it raised, if any.
    """

    status: CaseStatus
    actual: Any = None
    raised: RunError | None = None


class SampleResult(CamelModel):
    """The judged result of one sample case, as shown to the user.

    Attributes:
        index: The case's position.
        status: The case's outcome.
        function: The function the case called, or None for a script.
        args: The case's arguments.
        steps: A script's steps, or None for a call.
        expected: The expected value of a value case.
        expected_error: The expected exception of an exception case.
        actual: The returned value.
        error: The raised exception, if any.
        stdout: Captured user output.
        duration_ms: How long the case took.
    """

    index: int
    status: CaseStatus
    function: str | None = None
    args: dict[str, Any] = {}
    steps: list[StepResult] | None = None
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


class CourseChapterFile(CamelModel):
    """One chapter as ``course.json`` writes it.

    Attributes:
        pattern: The pattern the chapter teaches.
        title: The chapter's title.
        exercises: Its exercises' slugs, easy to hard.
    """

    model_config = ConfigDict(extra="forbid")

    pattern: Pattern
    title: str = Field(min_length=1)
    exercises: list[str] = Field(min_length=1)


class CourseFile(CamelModel):
    """The contents of ``course.json``.

    Attributes:
        chapters: The chapters, in the order of the course.
    """

    model_config = ConfigDict(extra="forbid")

    chapters: list[CourseChapterFile]


class CourseChapter(BaseModel):
    """A loaded chapter of the course.

    Attributes:
        pattern: The pattern the chapter teaches.
        title: The chapter's title.
        lesson: Its lesson in Markdown.
        slugs: Its exercises, easy to hard.
    """

    model_config = ConfigDict(frozen=True)

    pattern: Pattern
    title: str
    lesson: str
    slugs: list[str]


class Course(BaseModel):
    """The loaded essentials course.

    Attributes:
        chapters: The chapters, in order.
    """

    model_config = ConfigDict(frozen=True)

    chapters: list[CourseChapter]


class CourseExerciseView(BaseModel):
    """One exercise of the course, with the user's status.

    Attributes:
        slug: The exercise's slug.
        title: Its title.
        difficulty: Its difficulty.
        status: The user's status.
    """

    slug: str
    title: str
    difficulty: Difficulty
    status: ExerciseStatus


class CourseChapterView(BaseModel):
    """One chapter of the course, with the user's progress.

    Attributes:
        pattern: The pattern the chapter teaches.
        title: The chapter's title.
        lesson: Its lesson in Markdown.
        exercises: Its exercises with their status.
        solved: How many of them are solved.
    """

    pattern: Pattern
    title: str
    lesson: str
    exercises: list[CourseExerciseView]
    solved: int


class CourseView(BaseModel):
    """The course with the user's progress.

    Attributes:
        chapters: The chapters, in order.
        next: The first exercise not yet solved, or None when all are.
    """

    chapters: list[CourseChapterView]
    next: CourseExerciseView | None


TutorAction = Literal[
    "hint",
    "review",
    "mock",
    "chat",
    "solution",
]
TutorRole = Literal["user", "assistant"]


class TutorSettings(BaseModel):
    """How to reach the LLM provider.

    Attributes:
        base_url: An OpenAI-compatible API, ``/v1`` included.
        model: The provider's own name for the model.
        api_key: The key, left out of the repr. Empty turns the tutor off.
    """

    model_config = ConfigDict(frozen=True)

    base_url: str
    model: str
    api_key: str = Field(repr=False)

    @property
    def enabled(self) -> bool:
        """Whether there is a key."""
        return bool(self.api_key)


class TutorMessage(BaseModel):
    """One message of a tutor conversation.

    Attributes:
        id: The message's id, in the order of the conversation.
        role: Who wrote it.
        action: The tutor action it belongs to.
        content: The text.
        created_at: When it was saved.
    """

    id: int
    role: TutorRole
    action: TutorAction
    content: str
    created_at: datetime


class TutorAttempt(BaseModel):
    """What the tutor may know of an attempt: nothing about the hidden cases.

    Attributes:
        code: The code that was judged.
        has_syntax_error: Whether it failed to parse.
        syntax_error: Where it failed, when that is known.
        sample_results: The judged samples.
    """

    code: str
    has_syntax_error: bool
    syntax_error: SyntaxErrorInfo | None = None
    sample_results: list[SampleResult]


class ChatMessage(TypedDict):
    """One message of a request to the LLM provider.

    Attributes:
        role: Who wrote it; ``system`` holds the instructions.
        content: The text.
    """

    role: Literal["system", "user", "assistant"]
    content: str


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
        timed_seconds: How long the timed test took, only in the answer to the submit
            that solved one. None whenever an attempt is read.
    """

    code: str
    sample_results: list[SampleResult]
    hidden_summary: HiddenSummary | None
    syntax_error: SyntaxErrorInfo | None
    timed_seconds: int | None = None


class AttemptPage(CamelModel):
    """A page of the history, newest first.

    Attributes:
        items: The attempts on this page.
        next_before: Pass as ``before`` for the next page, or None on the last page.
    """

    items: list[AttemptSummary]
    next_before: int | None


class Progress(CamelModel):
    """A summary of what the user has solved.

    Attributes:
        solved_by_difficulty: How many exercises are solved, for every difficulty.
        total_by_difficulty: How many exercises there are, for every difficulty.
        submits: How many submits the user has made.
        streak_days: Consecutive days with an accepted submit, ending today or
            yesterday.
    """

    solved_by_difficulty: dict[Difficulty, int]
    total_by_difficulty: dict[Difficulty, int]
    submits: int
    streak_days: int


class OpenTimedRun(CamelModel):
    """A timed test that is still running.

    Attributes:
        slug: The exercise's slug.
        title: The exercise's title.
        time_limit_seconds: The limit the user chose.
        remaining_ms: The time left when this was read. The browser counts down from
            it, so its clock need not agree with the server's.
    """

    slug: str
    title: str
    time_limit_seconds: int
    remaining_ms: int
