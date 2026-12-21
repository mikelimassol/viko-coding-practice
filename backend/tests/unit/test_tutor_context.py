"""What the tutor is told: only what the user can see, written as the UI does."""

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from services.catalog import load_catalog
from services.models import (
    Exercise,
    SampleResult,
    TutorAttempt,
    TutorMessage,
)
from services.tutor import (
    HISTORY_MESSAGES,
    build_messages,
)
from services.tutor_context import (
    MAX_RESULTS,
    MAX_SHOWN,
    attempt_text,
    problem_text,
)
from tests.helpers import (
    HIDDEN_SENTINEL,
    write_exercise,
)

SOLUTION_SENTINEL = "solution-sentinel-51c2"
EXPLANATION_SENTINEL = "explanation-sentinel-9d0e"


def _exercise(
    tmp_path: Path,
    **overrides: Any,
) -> Exercise:
    """Write an exercise whose hidden data, solution and explanation hold sentinels."""
    folder = write_exercise(
        root=tmp_path,
        solution=f"def echo(value):\n    return value  # {SOLUTION_SENTINEL}\n",
        **overrides,
    )
    explanation = folder / "explanation.md"
    explanation.write_text(
        data=explanation.read_text().replace(
            "About Idea.",
            f"About Idea. {EXPLANATION_SENTINEL}",
        )
    )
    return load_catalog(root=tmp_path).get(slug="echo")


def _message(
    action: str,
    role: str = "user",
    content: str = "text",
    id: int = 1,
) -> TutorMessage:
    return TutorMessage.model_validate(
        obj={
            "id": id,
            "role": role,
            "action": action,
            "content": content,
            "created_at": datetime.now(tz=UTC),
        }
    )


def _sent(messages: list[Any]) -> str:
    return "\n".join(message["content"] for message in messages)


HIDDEN_VALUE_CASES = [
    {"args": {"value": HIDDEN_SENTINEL}, "expected": HIDDEN_SENTINEL},
    {"args": {"value": 2}, "expected": f"{HIDDEN_SENTINEL}-2"},
    {"args": {"value": 3}, "error": {"type": "ValueError", "message": HIDDEN_SENTINEL}},
]
HIDDEN_SCRIPT_CASES = [
    {"script": [{"run": f"echo('{HIDDEN_SENTINEL}')", "expected": HIDDEN_SENTINEL}]},
    {"script": [{"run": "echo(1)", "expected": HIDDEN_SENTINEL}]},
    {"script": [{"run": "x = echo(2)"}, {"run": "x", "expected": 2}]},
]


@pytest.mark.parametrize(
    argnames="hidden",
    argvalues=[HIDDEN_VALUE_CASES, HIDDEN_SCRIPT_CASES],
    ids=["value-cases", "script-cases"],
)
@pytest.mark.parametrize(
    argnames="action",
    argvalues=["hint", "review", "mock", "chat", "solution"],
)
def test_no_hidden_case_solution_or_explanation_reaches_the_provider(
    tmp_path: Path,
    hidden: list[dict[str, Any]],
    action: str,
) -> None:
    exercise = _exercise(
        tmp_path=tmp_path,
        hidden=hidden,
    )
    attempt = TutorAttempt(
        code="def echo(value): return value",
        has_syntax_error=False,
        sample_results=[
            SampleResult(
                index=0,
                status="passed",
                function="echo",
                args={"value": 1},
                expected=1,
                actual=1,
            )
        ],
    )
    sent = _sent(
        messages=build_messages(
            exercise=exercise,
            action=action,  # type: ignore[arg-type]
            code=attempt.code,
            message="Help me.",
            attempt=attempt,
            history=[_message(action="hint")],
        )
    )
    assert "Return the value." in sent
    for sentinel in (HIDDEN_SENTINEL, SOLUTION_SENTINEL, EXPLANATION_SENTINEL):
        assert sentinel not in sent
    assert "hidden" not in sent.split("# The problem")[1].lower()


def test_the_problem_holds_the_prompt_examples_constraints_and_starter(
    tmp_path: Path,
) -> None:
    exercise = _exercise(
        tmp_path=tmp_path,
        examples=[{"input": "echo(1)", "output": "1", "explanation": "It's 1."}],
        constraints=["0 <= value <= 9"],
    )
    text = problem_text(exercise=exercise)
    assert text.startswith("# The problem: Echo")
    parts = ("Return the value.", "echo(1)\n# gives 1", "It's 1.", "- 0 <= value <= 9")
    for part in parts:
        assert part in text
    assert exercise.starter.strip() in text


def test_without_an_attempt_the_tutor_hears_that_nothing_ran() -> None:
    text = attempt_text(
        code="x = 1",
        attempt=None,
    )
    assert "```\nx = 1\n```" in text
    assert "haven't run it yet" in text


def test_code_with_backticks_gets_a_longer_fence() -> None:
    text = attempt_text(
        code='s = "```"',
        attempt=None,
    )
    assert '````\ns = "```"\n````' in text


def test_results_of_older_code_are_marked_as_older() -> None:
    attempt = TutorAttempt(
        code="old",
        has_syntax_error=True,
        sample_results=[],
    )
    text = attempt_text(
        code="new",
        attempt=attempt,
    )
    assert "from before I changed the code: the code had a syntax error" in text


def test_a_failed_call_shows_the_call_the_expectation_and_the_answer() -> None:
    attempt = TutorAttempt(
        code="c",
        has_syntax_error=False,
        sample_results=[
            SampleResult(
                index=0,
                status="wrong_answer",
                function="reverse",
                args={"head": {"$list": [1, 2]}},
                expected={"$list": [2, 1]},
                actual={"$list": [1]},
                stdout="debug\n",
            ),
            SampleResult.model_validate(
                obj={
                    "index": 1,
                    "status": "runtime_error",
                    "function": "reverse",
                    "args": {"head": None},
                    "expected": None,
                    "error": {
                        "type": "AttributeError",
                        "message": "no next",
                        "line": 2,
                        "traceback": "AttributeError: no next",
                    },
                }
            ),
        ],
    )
    text = attempt_text(
        code="c",
        attempt=attempt,
    )
    assert "Sample 1: wrong answer\nreverse(1 → 2)\nExpected: 2 → 1" in text
    assert "Returned: 1 → None\nPrinted: debug" in text
    assert "Sample 2: runtime error\nreverse(None)" in text
    assert "Raised: AttributeError: no next" in text
    assert "Returned" not in text.split("Sample 2")[1]


def test_a_script_shows_its_lines_and_the_step_that_failed() -> None:
    attempt = TutorAttempt.model_validate(
        obj={
            "code": "c",
            "has_syntax_error": False,
            "sample_results": [
                {
                    "index": 0,
                    "status": "wrong_answer",
                    "steps": [
                        {"run": "s = Stack()", "status": "passed"},
                        {
                            "run": "s.pop()",
                            "expected": 3,
                            "status": "wrong_answer",
                            "actual": 4,
                        },
                        {
                            "run": "s.pop()",
                            "error": {"type": "IndexError", "message": "empty"},
                            "status": "wrong_answer",
                            "raised": {
                                "type": "KeyError",
                                "message": "0",
                                "line": 1,
                                "traceback": "",
                            },
                        },
                    ],
                }
            ],
        }
    )
    text = attempt_text(
        code="c",
        attempt=attempt,
    )
    assert (
        "s = Stack()\n"
        "s.pop()  # expected 3\n"
        "    ^ wrong answer\n"
        "    gave 4\n"
        "s.pop()  # raises IndexError('empty')\n"
        "    ^ wrong answer\n"
        "    raised KeyError: 0"
    ) in text


def test_long_output_is_cut() -> None:
    attempt = TutorAttempt(
        code="c",
        has_syntax_error=False,
        sample_results=[
            SampleResult(
                index=0,
                status="passed",
                function="f",
                args={},
                expected=1,
                actual=1,
                stdout="x" * (MAX_SHOWN * 2),
            )
        ],
    )
    text = attempt_text(
        code="c",
        attempt=attempt,
    )
    printed = text.split("Printed: ")[1].split("\n")[0]
    assert printed == "x" * (MAX_SHOWN - len("Printed: ")) + "… (cut)"


def test_only_the_latest_messages_go_with_a_request(tmp_path: Path) -> None:
    history = [
        _message(
            action="chat",
            role="user" if index % 2 == 0 else "assistant",
            content=f"message {index}",
            id=index,
        )
        for index in range(HISTORY_MESSAGES + 4)
    ]
    messages = build_messages(
        exercise=_exercise(tmp_path=tmp_path),
        action="chat",
        code="c",
        message="Next.",
        attempt=None,
        history=history,
    )
    assert len(messages) == HISTORY_MESSAGES + 2
    assert messages[0]["role"] == "system"
    assert messages[1] == {"role": "user", "content": "message 4"}
    assert messages[-1]["role"] == "user"
    assert messages[-1]["content"].startswith("Next.\n\nMy current code:")


@pytest.mark.parametrize(
    argnames=("history", "interview"),
    argvalues=[
        ([], False),
        (["hint"], False),
        (["mock", "chat"], True),
        (["hint", "mock"], True),
    ],
)
def test_a_chat_goes_on_with_a_mock_interview(
    tmp_path: Path,
    history: list[str],
    interview: bool,
) -> None:
    messages = build_messages(
        exercise=_exercise(tmp_path=tmp_path),
        action="chat",
        code="c",
        message="My answer.",
        attempt=None,
        history=[_message(action=action) for action in history],
    )
    assert ("one question at a time" in messages[0]["content"]) is interview


@pytest.mark.parametrize(
    argnames=("action", "allows_solution"),
    argvalues=[
        ("hint", False),
        ("review", False),
        ("mock", False),
        ("chat", False),
        ("solution", True),
    ],
)
def test_only_the_solution_action_allows_a_full_solution(
    tmp_path: Path,
    action: str,
    allows_solution: bool,
) -> None:
    instructions = build_messages(
        exercise=_exercise(tmp_path=tmp_path),
        action=action,  # type: ignore[arg-type]
        code="c",
        message="m",
        attempt=None,
        history=[],
    )[0]["content"]
    assert ("Never write the full solution" in instructions) is not allows_solution


def test_an_attempt_with_no_results_says_the_runner_failed() -> None:
    text = attempt_text(
        code="c",
        attempt=TutorAttempt(
            code="c",
            has_syntax_error=False,
            sample_results=[],
        ),
    )
    assert text.endswith(
        "Results of my last sample tests: the code runner failed, so there are "
        "no results."
    )


def test_a_syntax_error_says_where_when_that_is_known() -> None:
    attempt = TutorAttempt.model_validate(
        obj={
            "code": "c",
            "has_syntax_error": True,
            "syntax_error": {"message": "invalid syntax", "line": 3, "column": 5},
            "sample_results": [],
        }
    )
    text = attempt_text(
        code="c",
        attempt=attempt,
    )
    assert text.endswith(
        "the code had a syntax error on line 3 (invalid syntax), so nothing ran."
    )


def test_all_the_results_together_are_cut_too() -> None:
    steps = [{"run": f"s.push({index})", "status": "passed"} for index in range(5000)]
    attempt = TutorAttempt.model_validate(
        obj={
            "code": "c",
            "has_syntax_error": False,
            "sample_results": [{"index": 0, "status": "passed", "steps": steps}],
        }
    )
    text = attempt_text(
        code="c",
        attempt=attempt,
    )
    results = text.split("```\n")[-1]
    assert len(results) < MAX_RESULTS + 50
    assert "… (cut)" in results
