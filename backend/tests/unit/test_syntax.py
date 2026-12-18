"""The syntax check, which compiles in its own process."""

import subprocess
from pathlib import Path
from typing import Any

import pytest

from services import syntax
from services.syntax import check_syntax


def test_check_syntax_reports_line_and_column() -> None:
    error = check_syntax(code="def f(:\n")
    assert error is not None
    assert error.line == 1
    assert error.column is not None


def test_check_syntax_rejects_null_bytes() -> None:
    assert check_syntax(code="x = 1\0") is not None


def test_check_syntax_reports_source_too_complex_to_parse() -> None:
    assert check_syntax(code="-" * 20000 + "1") is not None


def test_check_syntax_accepts_valid_code() -> None:
    assert check_syntax(code="x = 1\n") is None


@pytest.mark.parametrize(
    ("code", "line"),
    [
        ("x = 1\nreturn x\n", 2),
        ("x = 1\n\nbreak\n", 3),
        ("def f(a, a):\n    pass\n", 1),
    ],
    ids=["return-outside-function", "break-outside-loop", "duplicate-parameter"],
)
def test_check_syntax_reports_compile_time_errors(
    code: str,
    line: int,
) -> None:
    error = check_syntax(code=code)
    assert error is not None
    assert error.line == line


def test_odd_but_valid_code_compiles() -> None:
    assert check_syntax(code="x = 1 is 1\ny = '\\d'\nname = 'caf\u00e9'\n") is None


@pytest.mark.parametrize(
    "outcome",
    [
        subprocess.CompletedProcess(args=[], returncode=-9, stdout=b""),
        subprocess.TimeoutExpired(cmd="python", timeout=1),
    ],
    ids=["killed", "too-slow"],
)
def test_a_check_that_hits_its_limits_is_too_complex(
    outcome: Any,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def run(*args: Any, **kwargs: Any) -> Any:
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(
        target=subprocess,
        name="run",
        value=run,
    )
    error = check_syntax(code="x = 1")
    assert error is not None
    assert error.message == "Source too complex to parse"


def test_a_broken_check_is_not_blamed_on_the_code(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    script = tmp_path / "broken.py"
    script.write_text(data="raise OSError('broken')")
    monkeypatch.setattr(
        target=syntax,
        name="COMPILE_SCRIPT",
        value=script,
    )
    with pytest.raises(subprocess.CalledProcessError):
        check_syntax(code="x = 1")
