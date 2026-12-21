"""Write what the tutor may know about the problem and the user's attempt.

Only what the user can see goes in. Hidden cases, the hidden summary, the reference
solution and its explanation never do (PLAN.md §8).
"""

from collections.abc import Sequence

from services.models import (
    Exercise,
    SampleResult,
    StepResult,
    TutorAttempt,
)
from services.python_text import (
    call_text,
    show,
    step_text,
)

# A user's code can return or print far more than the tutor needs: each line of the
# results is cut at MAX_SHOWN characters, and all of them at MAX_RESULTS.
MAX_SHOWN = 2000
MAX_RESULTS = 12_000


def problem_text(exercise: Exercise) -> str:
    """Write the problem statement.

    Args:
        exercise: The exercise.

    Returns:
        The title, prompt, examples, constraints and starter code in Markdown.
    """
    meta = exercise.meta
    parts = [f"# The problem: {meta.title}", exercise.prompt.strip()]
    for example in meta.examples:
        text = f"Example:\n{_fenced(text=f'{example.input}\n# gives {example.output}')}"
        if example.explanation:
            text += f"\n{example.explanation}"
        parts.append(text)
    if meta.constraints:
        parts.append("Constraints:\n" + "\n".join(f"- {c}" for c in meta.constraints))
    parts.append(f"Starter code:\n{_fenced(text=exercise.starter)}")
    return "\n\n".join(parts)


def attempt_text(
    code: str,
    attempt: TutorAttempt | None,
) -> str:
    """Write the user's code and the results of their last sample tests.

    Args:
        code: The code in the editor.
        attempt: Their latest run or submit, or None if there is none.

    Returns:
        Both in Markdown.
    """
    parts = [f"My current code:\n{_fenced(text=code)}"]
    if attempt is None:
        parts.append("I haven't run it yet.")
        return "\n\n".join(parts)
    heading = "Results of my last sample tests"
    if attempt.code != code:
        heading += ", from before I changed the code"
    if attempt.has_syntax_error:
        parts.append(f"{heading}: {_syntax_error_text(attempt=attempt)}")
    elif not attempt.sample_results:
        parts.append(f"{heading}: the code runner failed, so there are no results.")
    else:
        parts.append(
            f"{heading}:\n{_fenced(text=_results(results=attempt.sample_results))}"
        )
    return "\n\n".join(parts)


def _syntax_error_text(attempt: TutorAttempt) -> str:
    """Say that the code didn't parse, and where, when that is known.

    Args:
        attempt: An attempt with a syntax error.

    Returns:
        A sentence.
    """
    error = attempt.syntax_error
    if error is None:
        return "the code had a syntax error, so nothing ran."
    where = "" if error.line is None else f" on line {error.line}"
    return f"the code had a syntax error{where} ({error.message}), so nothing ran."


def _fenced(text: str) -> str:
    """Put text into a Markdown code block that its own backticks can't end.

    Args:
        text: The text.

    Returns:
        The code block.
    """
    fence = "```"
    while fence in text:
        fence += "`"
    return f"{fence}\n{text.rstrip()}\n{fence}"


def _cut(text: str) -> str:
    """Shorten a long text.

    Args:
        text: The text.

    Returns:
        At most ``MAX_SHOWN`` characters of it, with a note if any are missing.
    """
    return _shorten(
        text=text,
        limit=MAX_SHOWN,
    )


def _shorten(
    text: str,
    limit: int,
) -> str:
    """Shorten a text to a limit.

    Args:
        text: The text.
        limit: The most characters to keep.

    Returns:
        The text, or its first ``limit`` characters with a note that more is missing.
    """
    if len(text) <= limit:
        return text
    return f"{text[:limit]}… (cut)"


def _results(results: Sequence[SampleResult]) -> str:
    """Write the sample results.

    Args:
        results: The judged samples.

    Returns:
        One block of lines per sample.
    """
    text = "\n\n".join(
        "\n".join(_cut(text=line) for line in _result_lines(result=result))
        for result in results
    )
    return _shorten(
        text=text,
        limit=MAX_RESULTS,
    )


def _result_lines(result: SampleResult) -> list[str]:
    """Write one sample's result.

    Args:
        result: The judged sample.

    Returns:
        Its lines.
    """
    lines = [f"Sample {result.index + 1}: {_words(status=result.status)}"]
    if result.steps is not None:
        for step in result.steps:
            lines.extend(_step_lines(step=step))
    else:
        lines.append(
            call_text(
                function=result.function or "",
                args=result.args,
            )
        )
        lines.append(f"Expected: {show(value=result.expected)}")
        if result.status in ("passed", "wrong_answer") and result.error is None:
            lines.append(f"Returned: {show(value=result.actual)}")
    if result.error is not None:
        lines.append(f"Raised: {result.error.traceback or result.error.type}")
    if result.stdout:
        lines.append(f"Printed: {result.stdout}")
    return lines


def _step_lines(step: StepResult) -> list[str]:
    """Write one script step's result.

    Args:
        step: The judged step.

    Returns:
        Its line of Python, and what went wrong if it didn't pass.
    """
    lines = [step_text(step=step)]
    if step.status == "passed":
        return lines
    lines.append(f"    ^ {_words(status=step.status)}")
    if step.raised is not None:
        lines.append(f"    raised {step.raised.type}: {step.raised.message}")
    elif step.status == "wrong_answer" and step.checks_value:
        lines.append(f"    gave {show(value=step.actual)}")
    return lines


def _words(status: str) -> str:
    """Write a status as words.

    Args:
        status: The status.

    Returns:
        Text such as ``wrong answer``.
    """
    return status.replace(
        "_",
        " ",
    )
