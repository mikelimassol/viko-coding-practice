"""Models that services take and return, and the camelCase base they share."""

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
    time_limit_ms: int = Field(gt=0, le=10_000)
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
