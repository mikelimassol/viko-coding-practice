"""Models of the authoring tools."""

from typing import (
    Annotated,
    Any,
    Literal,
)

from pydantic import (
    BaseModel,
    ConfigDict,
    Discriminator,
    Field,
    Tag,
    model_validator,
)

from services.models import ExerciseMeta

Args = dict[str, Any]


class ScriptLine(BaseModel):
    """One line of a script, with what it gives but not the answer itself.

    The author writes ``"line"``, ``{"check": "line"}`` or ``{"raises": "line"}``.

    Attributes:
        run: The line of Python.
        gives: Whether its value or its exception is checked.
    """

    model_config = ConfigDict(extra="forbid")

    run: str
    gives: Literal["nothing", "value", "error"] = "nothing"

    @model_validator(mode="before")
    @classmethod
    def _read_mark(
        cls,
        data: Any,
    ) -> Any:
        """Read the author's short form.

        Args:
            data: What the author wrote.

        Returns:
            The fields, or the data unchanged for Pydantic to reject.
        """
        if isinstance(data, str):
            return {"run": data}
        if isinstance(data, dict) and len(data) == 1:
            for mark, gives in (("check", "value"), ("raises", "error")):
                if mark in data:
                    return {"run": data[mark], "gives": gives}
        return data


class ScriptInput(BaseModel):
    """A script case without its answers, for class-based exercises.

    Attributes:
        script: The lines.
    """

    model_config = ConfigDict(extra="forbid")

    script: list[ScriptLine] = Field(min_length=1)


def _input_kind(case: Any) -> str:
    """Tell a script from the arguments of a call.

    Args:
        case: The case as JSON data, or already a model.

    Returns:
        ``script`` or ``args``.
    """
    if isinstance(case, ScriptInput):
        return "script"
    return "script" if isinstance(case, dict) and case.keys() == {"script"} else "args"


CaseInput = Annotated[
    Annotated[Args, Tag("args")] | Annotated[ScriptInput, Tag("script")],
    Discriminator(_input_kind),
]


class Draft(BaseModel):
    """What an author writes; the case files are built from it.

    Attributes:
        meta: The parsed ``exercise.json``.
        solution: Source of the fast reference solution.
        brute: Source of the slow, obviously correct solution.
        generate: Source of the case generator.
        support: The source of each support module, by name.
    """

    model_config = ConfigDict(frozen=True)

    meta: ExerciseMeta
    solution: str
    brute: str
    generate: str
    support: dict[str, str]


class GeneratedCases(BaseModel):
    """What ``generate(seed)`` returns: inputs only, never expected values.

    Attributes:
        samples: The visible cases.
        small: Hidden cases that both solutions must agree on.
        large: Hidden cases that ``brute.py`` is too slow for.
    """

    model_config = ConfigDict(extra="forbid")

    samples: list[CaseInput] = Field(min_length=2)
    small: list[CaseInput] = Field(min_length=1)
    large: list[CaseInput] = Field(min_length=1)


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
