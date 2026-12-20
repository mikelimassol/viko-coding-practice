"""Drafts, attempts and exercise status persist through the real database."""

import threading
from collections.abc import Callable
from pathlib import Path

import pytest
from sqlalchemy import (
    Engine,
    func,
    inspect,
    select,
)

from exceptions import (
    AttemptNotFoundError,
    RunnerUnavailableError,
)
from repositories import (
    attempt as attempt_repository,
    user as user_repository,
)
from repositories.database import session_scope
from repositories.models import (
    Attempt,
    Draft,
)
from services import (
    attempts,
    draft,
)
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.models import (
    AttemptDetail,
    Exercise,
    Kind,
    RunnerStatus,
    SandboxOutput,
    Verdict,
)
from tests.helpers import (
    HIDDEN_SENTINEL,
    FakeSandbox,
    ok_result,
    write_exercise,
)

SOLUTION = "def echo(value):\n    return value\n"


def _exercise(
    tmp_path: Path,
    slug: str = "echo",
) -> Exercise:
    write_exercise(
        root=tmp_path,
        slug=slug,
    )
    return load_catalog(root=tmp_path).get(slug=slug)


def _user(
    engine: Engine,
    email: str = "ada@example.com",
) -> int:
    with session_scope(engine=engine) as session:
        return user_repository.create_user(
            session=session,
            email=email,
            password_hash="not-a-real-hash",
        ).id


def _accepted(kind: Kind) -> SandboxOutput:
    values = [1, "a"] + ([2, HIDDEN_SENTINEL, [3]] if kind == "submit" else [])
    return SandboxOutput(
        results=[
            ok_result(
                index=i,
                value=v,
            )
            for i, v in enumerate(values)
        ],
        ended="exited",
    )


def _record(
    engine: Engine,
    exercise: Exercise,
    user_id: int,
    kind: Kind = "submit",
    code: str = SOLUTION,
    sandbox: FakeSandbox | None = None,
) -> AttemptDetail:
    return attempts.judge_and_record(
        engine=engine,
        sandbox=sandbox or FakeSandbox(outputs=[_accepted(kind=kind)]),
        user_id=user_id,
        exercise=exercise,
        kind=kind,
        code=code,
    )


def test_judge_and_record_saves_draft_and_attempt_together(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    detail = _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
    )
    assert detail.verdict == "accepted"
    assert detail.slug == "echo"
    assert detail.title == "Echo"
    assert detail.hidden_summary is not None
    assert detail.hidden_summary.passed == 3
    assert detail.code == SOLUTION
    with session_scope(engine=engine) as session:
        assert (
            draft.get_draft(
                session=session,
                user_id=user_id,
                slug="echo",
            )
            == SOLUTION
        )
        stored = session.get_one(
            entity=Attempt,
            ident=detail.id,
        )
        assert stored.hidden_summary is not None
        assert HIDDEN_SENTINEL not in str(stored.sample_results)
        assert attempts.get_attempt(
            session=session,
            catalog=Catalog(exercises=[exercise]),
            user_id=user_id,
            attempt_id=detail.id,
        ) == detail.model_copy(update={"syntax_error": None})


def test_no_connection_is_held_while_the_sandbox_runs(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    checked_out: list[int] = []
    sandbox = FakeSandbox(
        outputs=[_accepted(kind="run")],
        on_run=lambda: checked_out.append(engine.pool.checkedout()),  # type: ignore[attr-defined]
    )
    _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        kind="run",
        sandbox=sandbox,
    )
    assert checked_out == [0]


def test_draft_upsert_replaces_code_and_moves_updated_at(engine: Engine) -> None:
    user_id = _user(engine=engine)
    with session_scope(engine=engine) as session:
        draft.save_draft(
            session=session,
            user_id=user_id,
            slug="echo",
            code="first",
        )
    with session_scope(engine=engine) as session:
        first = session.get_one(
            entity=Draft,
            ident=(user_id, "echo"),
        ).updated_at
    with session_scope(engine=engine) as session:
        draft.save_draft(
            session=session,
            user_id=user_id,
            slug="echo",
            code="second",
        )
    with session_scope(engine=engine) as session:
        assert session.scalar(statement=select(func.count()).select_from(Draft)) == 1
        row = session.get_one(
            entity=Draft,
            ident=(user_id, "echo"),
        )
        assert row.code == "second"
        assert row.updated_at > first


def test_syntax_error_starts_no_sandbox_and_is_recorded(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    sandbox = FakeSandbox()
    detail = _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        code="def (:\n",
        sandbox=sandbox,
    )
    assert sandbox.runs == 0
    assert detail.verdict == "syntax_error"
    assert detail.syntax_error is not None
    assert detail.syntax_error.line == 1
    with session_scope(engine=engine) as session:
        reread = attempts.get_attempt(
            session=session,
            catalog=Catalog(exercises=[exercise]),
            user_id=user_id,
            attempt_id=detail.id,
        )
    assert reread.syntax_error is not None
    assert reread.syntax_error.line == 1


def test_nul_in_code_is_recorded_as_syntax_error_without_the_sandbox(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    sandbox = FakeSandbox()
    detail = _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        code="x = 1\0\n",
        sandbox=sandbox,
    )
    assert sandbox.runs == 0
    assert detail.verdict == "syntax_error"
    assert "\0" not in detail.code
    assert "\ufffd" in detail.code
    with session_scope(engine=engine) as session:
        saved = draft.get_draft(
            session=session,
            user_id=user_id,
            slug="echo",
        )
    assert saved is not None
    assert "\0" not in saved


def test_nul_in_sample_output_is_stored(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    output = SandboxOutput(
        results=[
            ok_result(
                index=0,
                value="a\0b",
                stdout="out\0put",
            ),
            ok_result(
                index=1,
                value="a",
            ),
        ],
        ended="exited",
    )
    detail = _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        kind="run",
        sandbox=FakeSandbox(outputs=[output]),
    )
    assert detail.verdict == "wrong_answer"
    assert "\0" not in detail.sample_results[0].stdout
    assert "\ufffd" in detail.sample_results[0].stdout


def test_unavailable_runner_raises_and_saves_nothing(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    with pytest.raises(expected_exception=RunnerUnavailableError):
        _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            sandbox=FakeSandbox(available=False),
        )
    _assert_nothing_saved(engine=engine)


def test_runner_failing_mid_run_raises_and_saves_nothing(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    with pytest.raises(expected_exception=RunnerUnavailableError):
        _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            sandbox=FakeSandbox(
                error=RunnerUnavailableError(reason="Docker is not reachable")
            ),
        )
    _assert_nothing_saved(engine=engine)


def _assert_nothing_saved(engine: Engine) -> None:
    with session_scope(engine=engine) as session:
        assert session.scalar(statement=select(func.count()).select_from(Attempt)) == 0
        assert session.scalar(statement=select(func.count()).select_from(Draft)) == 0


def test_statuses_solved_attempted_not_started(
    engine: Engine,
    tmp_path: Path,
) -> None:
    solved = _exercise(
        tmp_path=tmp_path,
        slug="solved",
    )
    run_only = _exercise(
        tmp_path=tmp_path,
        slug="run-only",
    )
    failed = _exercise(
        tmp_path=tmp_path,
        slug="failed",
    )
    user_id = _user(engine=engine)
    _record(
        engine=engine,
        exercise=solved,
        user_id=user_id,
    )
    _record(
        engine=engine,
        exercise=run_only,
        user_id=user_id,
        kind="run",
    )
    _record(
        engine=engine,
        exercise=failed,
        user_id=user_id,
        sandbox=FakeSandbox(
            outputs=[
                SandboxOutput(
                    results=[
                        ok_result(
                            index=0,
                            value=9,
                        )
                    ],
                    ended="exited",
                )
            ]
        ),
    )
    with session_scope(engine=engine) as session:
        assert attempts.statuses(
            session=session,
            user_id=user_id,
        ) == {
            "solved": "solved",
            "run-only": "attempted",
            "failed": "attempted",
        }


def _three_attempts(
    engine: Engine,
    tmp_path: Path,
) -> tuple[Catalog, int, list[int]]:
    exercise = _exercise(tmp_path=tmp_path)
    other = _exercise(
        tmp_path=tmp_path,
        slug="other",
    )
    user_id = _user(engine=engine)
    ids = [
        _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            kind="run",
        ).id,
        _record(
            engine=engine,
            exercise=other,
            user_id=user_id,
            kind="run",
        ).id,
        _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            kind="run",
        ).id,
    ]
    return Catalog(exercises=[exercise, other]), user_id, ids


def test_list_attempts_newest_first_with_next_before(
    engine: Engine,
    tmp_path: Path,
) -> None:
    catalog, user_id, ids = _three_attempts(
        engine=engine,
        tmp_path=tmp_path,
    )
    with session_scope(engine=engine) as session:
        page = attempts.list_attempts(
            session=session,
            catalog=catalog,
            user_id=user_id,
            slug=None,
            verdict=None,
            kind=None,
            before=None,
            limit=2,
        )
        assert [item.id for item in page.items] == [ids[2], ids[1]]
        assert page.next_before == ids[1]
        rest = attempts.list_attempts(
            session=session,
            catalog=catalog,
            user_id=user_id,
            slug=None,
            verdict=None,
            kind=None,
            before=page.next_before,
            limit=2,
        )
        assert [item.id for item in rest.items] == [ids[0]]
        assert rest.next_before is None


def test_list_attempts_filters_by_slug(
    engine: Engine,
    tmp_path: Path,
) -> None:
    catalog, user_id, ids = _three_attempts(
        engine=engine,
        tmp_path=tmp_path,
    )
    with session_scope(engine=engine) as session:
        page = attempts.list_attempts(
            session=session,
            catalog=catalog,
            user_id=user_id,
            slug="other",
            verdict=None,
            kind=None,
            before=None,
            limit=10,
        )
    assert [item.id for item in page.items] == [ids[1]]
    assert page.items[0].title == "Echo"


@pytest.mark.parametrize(
    ("verdict", "kind", "expected"),
    [
        (None, None, [2, 1, 0]),
        (None, "submit", [2, 0]),
        (None, "run", [1]),
        ("accepted", None, [1, 0]),
        ("syntax_error", "submit", [2]),
        ("syntax_error", "run", []),
    ],
)
def test_list_attempts_filters_by_verdict_and_kind(
    engine: Engine,
    tmp_path: Path,
    verdict: Verdict | None,
    kind: Kind | None,
    expected: list[int],
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    made: list[tuple[Kind, str]] = [
        ("submit", SOLUTION),
        ("run", SOLUTION),
        ("submit", "def (:"),
    ]
    ids = [
        _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            kind=attempt_kind,
            code=code,
        ).id
        for attempt_kind, code in made
    ]
    with session_scope(engine=engine) as session:
        page = attempts.list_attempts(
            session=session,
            catalog=Catalog(exercises=[exercise]),
            user_id=user_id,
            slug=None,
            verdict=verdict,
            kind=kind,
            before=None,
            limit=10,
        )
    assert [item.id for item in page.items] == [ids[i] for i in expected]


def test_paging_a_filtered_list_skips_the_rest(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    kinds: list[Kind] = ["submit", "run", "submit", "run"]
    ids = [
        _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            kind=kind,
        ).id
        for kind in kinds
    ]
    seen: list[int] = []
    before: int | None = None
    with session_scope(engine=engine) as session:
        for _ in range(2):
            page = attempts.list_attempts(
                session=session,
                catalog=Catalog(exercises=[exercise]),
                user_id=user_id,
                slug=None,
                verdict=None,
                kind="submit",
                before=before,
                limit=1,
            )
            seen += [item.id for item in page.items]
            before = page.next_before
    assert seen == [ids[2], ids[0]]


def test_another_users_attempt_is_not_found(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    owner = _user(engine=engine)
    stranger = _user(
        engine=engine,
        email="bob@example.com",
    )
    detail = _record(
        engine=engine,
        exercise=exercise,
        user_id=owner,
    )
    catalog = Catalog(exercises=[exercise])
    with session_scope(engine=engine) as session:
        with pytest.raises(expected_exception=AttemptNotFoundError):
            attempts.get_attempt(
                session=session,
                catalog=catalog,
                user_id=stranger,
                attempt_id=detail.id,
            )
        page = attempts.list_attempts(
            session=session,
            catalog=catalog,
            user_id=stranger,
            slug=None,
            verdict=None,
            kind=None,
            before=None,
            limit=10,
        )
        assert page.items == []
        assert (
            attempts.statuses(
                session=session,
                user_id=stranger,
            )
            == {}
        )


def test_attempt_for_removed_exercise_is_skipped_and_not_found(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    detail = _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        kind="run",
    )
    empty = Catalog(exercises=[])
    with session_scope(engine=engine) as session:
        page = attempts.list_attempts(
            session=session,
            catalog=empty,
            user_id=user_id,
            slug=None,
            verdict=None,
            kind=None,
            before=None,
            limit=10,
        )
        assert page.items == []
        with pytest.raises(expected_exception=AttemptNotFoundError):
            attempts.get_attempt(
                session=session,
                catalog=empty,
                user_id=user_id,
                attempt_id=detail.id,
            )


def test_sample_args_keep_their_signature_order(
    engine: Engine,
    tmp_path: Path,
) -> None:
    # jsonb would re-sort these keys: shorter names come first.
    args = {"search_list": [1], "value": 1}
    write_exercise(
        root=tmp_path,
        samples=[{"args": args, "expected": 1}] * 2,
    )
    exercise = load_catalog(root=tmp_path).get(slug="echo")
    user_id = _user(engine=engine)
    detail = _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        kind="run",
    )
    assert list(detail.sample_results[0].args) == ["search_list", "value"]
    with session_scope(engine=engine) as session:
        reread = attempts.get_attempt(
            session=session,
            catalog=Catalog(exercises=[exercise]),
            user_id=user_id,
            attempt_id=detail.id,
        )
    assert list(reread.sample_results[0].args) == ["search_list", "value"]


def _busy_sandbox(on_run: Callable[[], None]) -> FakeSandbox:
    return FakeSandbox(
        outputs=[_accepted(kind="run")],
        on_run=on_run,
    )


def _draft_and_attempts(
    engine: Engine,
    user_id: int,
) -> tuple[str | None, int | None]:
    with session_scope(engine=engine) as session:
        return (
            draft.get_draft(
                session=session,
                user_id=user_id,
                slug="echo",
            ),
            session.scalar(statement=select(func.count()).select_from(Attempt)),
        )


def test_draft_saved_during_a_run_is_kept(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)

    def autosave() -> None:
        with session_scope(engine=engine) as session:
            draft.save_draft(
                session=session,
                user_id=user_id,
                slug="echo",
                code="newer",
            )

    _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        kind="run",
        sandbox=_busy_sandbox(on_run=autosave),
    )
    assert _draft_and_attempts(
        engine=engine,
        user_id=user_id,
    ) == ("newer", 1)


def test_draft_saved_during_a_slow_runner_check_is_kept(
    engine: Engine,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    user_id = _user(engine=engine)
    sandbox = FakeSandbox(outputs=[_accepted(kind="run")])
    check = sandbox.status

    def slow_check() -> RunnerStatus:
        with session_scope(engine=engine) as session:
            draft.save_draft(
                session=session,
                user_id=user_id,
                slug="echo",
                code="newer",
            )
        return check()

    monkeypatch.setattr(
        target=sandbox,
        name="status",
        value=slow_check,
    )
    _record(
        engine=engine,
        exercise=_exercise(tmp_path=tmp_path),
        user_id=user_id,
        kind="run",
        sandbox=sandbox,
    )
    assert _draft_and_attempts(
        engine=engine,
        user_id=user_id,
    ) == ("newer", 1)


def test_run_received_first_but_finishing_last_keeps_the_later_code(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)

    def second_run() -> None:
        _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            kind="run",
            code="second = 2",
        )

    _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        kind="run",
        code="first = 1",
        sandbox=_busy_sandbox(on_run=second_run),
    )
    assert _draft_and_attempts(
        engine=engine,
        user_id=user_id,
    ) == ("second = 2", 2)


def test_overlapping_run_received_last_and_finishing_last_wins(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    first_running = threading.Event()
    second_running = threading.Event()

    def hold_first() -> None:
        first_running.set()
        assert second_running.wait(timeout=10)

    first = threading.Thread(
        target=lambda: _record(
            engine=engine,
            exercise=exercise,
            user_id=user_id,
            kind="run",
            code="first = 1",
            sandbox=_busy_sandbox(on_run=hold_first),
        )
    )

    def finish_first() -> None:
        second_running.set()
        first.join(timeout=10)
        code, _ = _draft_and_attempts(
            engine=engine,
            user_id=user_id,
        )
        assert code == "first = 1"

    first.start()
    assert first_running.wait(timeout=10)
    _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
        kind="run",
        code="second = 2",
        sandbox=_busy_sandbox(on_run=finish_first),
    )
    assert _draft_and_attempts(
        engine=engine,
        user_id=user_id,
    ) == ("second = 2", 2)


def test_listing_attempts_does_not_load_code_or_results(
    engine: Engine,
    tmp_path: Path,
) -> None:
    exercise = _exercise(tmp_path=tmp_path)
    user_id = _user(engine=engine)
    _record(
        engine=engine,
        exercise=exercise,
        user_id=user_id,
    )
    with session_scope(engine=engine) as session:
        (row,) = attempt_repository.list_attempts(
            session=session,
            user_id=user_id,
            exercise_slug=None,
            verdict=None,
            kind=None,
            before=None,
            limit=10,
        )
        assert inspect(row).unloaded == {"code", "sample_results", "hidden_summary"}
