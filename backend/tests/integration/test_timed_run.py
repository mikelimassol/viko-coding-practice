"""Timed tests over real rows: one open test, the limit, and the best time."""

import time
from collections.abc import Callable
from datetime import timedelta
from pathlib import Path
from threading import (
    Barrier,
    Thread,
)

import pytest
from sqlalchemy import (
    Engine,
    select,
    update,
)

from exceptions import TimedRunOpenError
from repositories import user as user_repository
from repositories.database import session_scope
from repositories.models import TimedRun
from services import (
    attempts,
    timed_run,
)
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.models import (
    AttemptDetail,
    Kind,
    OpenTimedRun,
    SandboxOutput,
)
from tests.helpers import (
    HIDDEN_SENTINEL,
    FakeSandbox,
    ok_result,
    write_exercise,
)


@pytest.fixture
def catalog(tmp_path: Path) -> Catalog:
    """The ``echo`` and ``other`` exercises."""
    for slug in ("echo", "other"):
        write_exercise(
            root=tmp_path,
            slug=slug,
        )
    return load_catalog(root=tmp_path)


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


def _start(
    engine: Engine,
    catalog: Catalog,
    user_id: int,
    slug: str = "echo",
    limit: int = 600,
) -> OpenTimedRun:
    with session_scope(engine=engine) as session:
        return timed_run.start(
            session=session,
            catalog=catalog,
            user_id=user_id,
            exercise=catalog.get(slug=slug),
            time_limit_seconds=limit,
        )


def _get(
    engine: Engine,
    catalog: Catalog,
    user_id: int,
) -> OpenTimedRun | None:
    with session_scope(engine=engine) as session:
        return timed_run.get_open(
            session=session,
            catalog=catalog,
            user_id=user_id,
        )


def _end(
    engine: Engine,
    user_id: int,
) -> None:
    with session_scope(engine=engine) as session:
        timed_run.end(
            session=session,
            user_id=user_id,
        )


def _best(
    engine: Engine,
    user_id: int,
) -> dict[str, int]:
    with session_scope(engine=engine) as session:
        return timed_run.best_times(
            session=session,
            user_id=user_id,
        )


def _age(
    engine: Engine,
    seconds: int,
) -> None:
    """Move the start of the open tests into the past."""
    with session_scope(engine=engine) as session:
        session.execute(
            statement=update(table=TimedRun)
            .where(TimedRun.finished_at.is_(other=None))
            .values(started_at=TimedRun.started_at - timedelta(seconds=seconds)),
            execution_options={"synchronize_session": False},
        )


def _rows(engine: Engine) -> list[tuple[str | None, int | None]]:
    """Read each test's outcome and length in whole seconds, oldest first."""
    with session_scope(engine=engine) as session:
        return [
            (
                row.outcome,
                None
                if row.finished_at is None
                else int((row.finished_at - row.started_at).total_seconds()),
            )
            for row in session.scalars(statement=select(TimedRun).order_by(TimedRun.id))
        ]


def _judge(
    engine: Engine,
    catalog: Catalog,
    user_id: int,
    slug: str = "echo",
    kind: Kind = "submit",
    accepted: bool = True,
    on_run: Callable[[], None] | None = None,
) -> AttemptDetail:
    values = [1, "a", 2, HIDDEN_SENTINEL, [3]] if kind == "submit" else [1, "a"]
    if not accepted:
        values[0] = 9
    output = SandboxOutput(
        results=[
            ok_result(
                index=index,
                value=value,
            )
            for index, value in enumerate(values)
        ],
        ended="exited",
    )
    return attempts.judge_and_record(
        engine=engine,
        sandbox=FakeSandbox(
            outputs=[output],
            on_run=on_run,
        ),
        user_id=user_id,
        exercise=catalog.get(slug=slug),
        kind=kind,
        code="x = 1",
    )


def test_start_then_read_counts_down_from_the_start(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    assert (
        _get(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        )
        is None
    )
    started = _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    assert started.remaining_ms == 600_000
    _age(
        engine=engine,
        seconds=60,
    )
    read = _get(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    assert read is not None
    assert (read.slug, read.title, read.time_limit_seconds) == ("echo", "Echo", 600)
    assert 530_000 < read.remaining_ms < 540_000


def test_only_one_test_is_open_per_user(
    engine: Engine,
    catalog: Catalog,
) -> None:
    ada = _user(engine=engine)
    bob = _user(
        engine=engine,
        email="bob@example.com",
    )
    _start(
        engine=engine,
        catalog=catalog,
        user_id=ada,
    )
    with pytest.raises(expected_exception=TimedRunOpenError):
        _start(
            engine=engine,
            catalog=catalog,
            user_id=ada,
            slug="other",
        )
    _start(
        engine=engine,
        catalog=catalog,
        user_id=bob,
    )
    _end(
        engine=engine,
        user_id=ada,
    )
    _start(
        engine=engine,
        catalog=catalog,
        user_id=ada,
        slug="other",
    )


@pytest.mark.parametrize(
    argnames="after_an_overdue_test",
    argvalues=[False, True],
)
def test_two_starts_at_once_open_one_test(
    engine: Engine,
    catalog: Catalog,
    after_an_overdue_test: bool,
) -> None:
    user_id = _user(engine=engine)
    earlier: list[tuple[str | None, int | None]] = []
    if after_an_overdue_test:
        _start(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        )
        _age(
            engine=engine,
            seconds=700,
        )
        earlier = [("not_finished", 600)]
    barrier = Barrier(parties=2)
    refused: list[str] = []

    def begin(slug: str) -> None:
        barrier.wait()
        try:
            _start(
                engine=engine,
                catalog=catalog,
                user_id=user_id,
                slug=slug,
            )
        except TimedRunOpenError:
            refused.append(slug)

    threads = [
        Thread(
            target=begin,
            args=(slug,),
        )
        for slug in ("echo", "other")
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    assert len(refused) == 1
    assert _rows(engine=engine) == [*earlier, (None, None)]


def test_an_overdue_test_reads_as_over_and_makes_way_for_the_next(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    _age(
        engine=engine,
        seconds=700,
    )
    assert (
        _get(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        )
        is None
    )
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    # It ended when its limit passed, not when the next one started.
    assert _rows(engine=engine) == [("not_finished", 600), (None, None)]


def test_ending_early_is_not_finished_and_can_be_repeated(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    _age(
        engine=engine,
        seconds=100,
    )
    for _ in range(2):
        _end(
            engine=engine,
            user_id=user_id,
        )
    assert _rows(engine=engine) == [("not_finished", 100)]
    _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    assert (
        _best(
            engine=engine,
            user_id=user_id,
        )
        == {}
    )


def test_an_accepted_submit_in_time_solves_the_test(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    _age(
        engine=engine,
        seconds=100,
    )
    detail = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    assert detail.timed_seconds == 100
    assert _rows(engine=engine) == [("solved", 100)]
    again = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    assert again.timed_seconds is None


@pytest.mark.parametrize(
    argnames=("slug", "kind", "accepted"),
    argvalues=[
        ("echo", "run", True),
        ("echo", "submit", False),
        ("other", "submit", True),
    ],
)
def test_other_attempts_leave_the_test_open(
    engine: Engine,
    catalog: Catalog,
    slug: str,
    kind: Kind,
    accepted: bool,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    detail = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        slug=slug,
        kind=kind,
        accepted=accepted,
    )
    assert detail.timed_seconds is None
    assert _rows(engine=engine) == [(None, None)]


def test_a_submit_after_the_limit_never_counts(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    _age(
        engine=engine,
        seconds=601,
    )
    detail = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    assert detail.verdict == "accepted"
    assert detail.timed_seconds is None
    assert (
        _best(
            engine=engine,
            user_id=user_id,
        )
        == {}
    )


def test_a_submit_in_time_counts_even_if_judging_ends_after_the_limit(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    _age(
        engine=engine,
        seconds=599,
    )

    def outlast_the_limit() -> None:
        # The page keeps reading the test while the code is with the judge.
        while _get(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        ):
            time.sleep(0.05)

    detail = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        on_run=outlast_the_limit,
    )
    assert detail.timed_seconds == 599
    assert _rows(engine=engine) == [("solved", 599)]


def test_a_submit_from_before_the_start_leaves_the_test_open(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)

    def begin() -> None:
        _start(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        )

    detail = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        on_run=begin,
    )
    assert detail.timed_seconds is None
    assert _rows(engine=engine) == [(None, None)]


def test_a_test_ended_while_a_submit_is_judged_stays_not_finished(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    detail = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        on_run=lambda: _end(
            engine=engine,
            user_id=user_id,
        ),
    )
    assert detail.timed_seconds is None
    assert _rows(engine=engine) == [("not_finished", 0)]


def test_a_test_started_while_an_earlier_submit_is_judged_is_untouched(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )

    def replace() -> None:
        _age(
            engine=engine,
            seconds=700,
        )
        _start(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        )

    detail = _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        on_run=replace,
    )
    assert detail.timed_seconds is None
    assert _rows(engine=engine) == [("not_finished", 600), (None, None)]


def test_best_time_is_the_shortest_solved_test_of_each_exercise_and_user(
    engine: Engine,
    catalog: Catalog,
) -> None:
    ada = _user(engine=engine)
    bob = _user(
        engine=engine,
        email="bob@example.com",
    )
    for user_id, slug, seconds in (
        (ada, "echo", 300),
        (ada, "echo", 200),
        (ada, "echo", 250),
        (ada, "other", 400),
        (bob, "echo", 50),
    ):
        _start(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
            slug=slug,
        )
        _age(
            engine=engine,
            seconds=seconds,
        )
        _judge(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
            slug=slug,
        )
    assert _best(
        engine=engine,
        user_id=ada,
    ) == {"echo": 200, "other": 400}
    assert _best(
        engine=engine,
        user_id=bob,
    ) == {"echo": 50}


def test_another_users_test_is_neither_read_nor_ended(
    engine: Engine,
    catalog: Catalog,
) -> None:
    ada = _user(engine=engine)
    bob = _user(
        engine=engine,
        email="bob@example.com",
    )
    _start(
        engine=engine,
        catalog=catalog,
        user_id=ada,
    )
    assert (
        _get(
            engine=engine,
            catalog=catalog,
            user_id=bob,
        )
        is None
    )
    _end(
        engine=engine,
        user_id=bob,
    )
    assert (
        _judge(
            engine=engine,
            catalog=catalog,
            user_id=bob,
        ).timed_seconds
        is None
    )
    assert _rows(engine=engine) == [(None, None)]


def test_a_test_of_a_removed_exercise_is_hidden_and_makes_way_for_the_next(
    engine: Engine,
    catalog: Catalog,
) -> None:
    user_id = _user(engine=engine)
    _start(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    remaining = Catalog(exercises=[catalog.get(slug="other")])
    assert (
        _get(
            engine=engine,
            catalog=remaining,
            user_id=user_id,
        )
        is None
    )
    _start(
        engine=engine,
        catalog=remaining,
        user_id=user_id,
        slug="other",
    )
    assert _rows(engine=engine) == [("not_finished", 0), (None, None)]
