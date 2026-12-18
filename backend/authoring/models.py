"""Models of the authoring tools."""

from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
)

from services.models import ExerciseMeta

Args = dict[str, Any]


class Draft(BaseModel):
    """What an author writes; the case files are built from it.

    Attributes:
        meta: The parsed ``exercise.json``.
        solution: Source of the fast reference solution.
        brute: Source of the slow, obviously correct solution.
        generate: Source of the case generator.
    """

    model_config = ConfigDict(frozen=True)

    meta: ExerciseMeta
    solution: str
    brute: str
    generate: str


class GeneratedCases(BaseModel):
    """What ``generate(seed)`` returns: arguments only, never expected values.

    Attributes:
        samples: The visible cases.
        small: Hidden cases that both solutions must agree on.
        large: Hidden cases that ``brute.py`` is too slow for.
    """

    model_config = ConfigDict(extra="forbid")

    samples: list[Args] = Field(min_length=2)
    small: list[Args] = Field(min_length=1)
    large: list[Args] = Field(min_length=1)


class BuildReport(BaseModel):
    """The outcome of a successful build.

    Attributes:
        samples: How many sample cases there are.
        hidden: How many hidden cases there are.
        slowest_ms: The solution's time on its slowest large case.
        limit_ms: The exercise's time limit.
    """

    samples: int
    hidden: int
    slowest_ms: int
    limit_ms: int
