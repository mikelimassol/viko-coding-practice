"""Read and write rows in the timed_runs table."""

from datetime import (
    datetime,
    timedelta,
)

from sqlalchemy import (
    ColumnElement,
    DateTime,
    Interval,
    func,
    select,
    type_coerce,
    update,
)
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from repositories.models import TimedRun


def _deadline() -> ColumnElement[datetime]:
    """Build the SQL for when a test's limit passes.

    Returns:
        The start plus the limit.
    """
    # make_interval takes years, months, weeks, days, hours, minutes and seconds.
    limit = func.make_interval(0, 0, 0, 0, 0, 0, TimedRun.time_limit_seconds)
    return type_coerce(
        expression=TimedRun.started_at + limit,
        type_=DateTime(timezone=True),
    )


def close_timed_run(
    session: Session,
    user_id: int,
    only_overdue: bool = False,
) -> None:
    """End the user's open test, if there is one, as not finished.

    Args:
        session: Session whose transaction the write joins.
        user_id: The owner.
        only_overdue: Leave a test alone while its limit has not passed.
    """
    statement = update(table=TimedRun).where(
        TimedRun.user_id == user_id,
        TimedRun.finished_at.is_(other=None),
    )
    if only_overdue:
        statement = statement.where(_deadline() <= func.now())
    session.execute(
        statement=statement.values(
            outcome="not_finished",
            finished_at=func.least(_deadline(), func.now()),
        ),
        execution_options={"synchronize_session": False},
    )


def create_timed_run(
    session: Session,
    user_id: int,
    exercise_slug: str,
    time_limit_seconds: int,
) -> TimedRun | None:
    """Start a test, unless the user has an open one.

    Args:
        session: Session whose transaction the insert joins.
        user_id: The owner.
        exercise_slug: The exercise's slug.
        time_limit_seconds: The limit.

    Returns:
        The new test, or None if another one is open. Two starts at once can't both
        succeed, because the unique index decides.
    """
    return session.scalars(
        statement=insert(table=TimedRun)
        .values(
            user_id=user_id,
            exercise_slug=exercise_slug,
            time_limit_seconds=time_limit_seconds,
        )
        .on_conflict_do_nothing(
            index_elements=[TimedRun.user_id],
            index_where=TimedRun.finished_at.is_(other=None),
        )
        .returning(TimedRun)
    ).one_or_none()


def get_open_timed_run(
    session: Session,
    user_id: int,
) -> TimedRun | None:
    """Find the user's open test.

    Args:
        session: Session to query with.
        user_id: The owner.

    Returns:
        The test, or None if there is none or its limit has passed.
    """
    return session.scalars(
        statement=select(TimedRun).where(
            TimedRun.user_id == user_id,
            TimedRun.finished_at.is_(other=None),
            _deadline() > func.now(),
        )
    ).one_or_none()


def solve_timed_run(
    session: Session,
    user_id: int,
    exercise_slug: str,
    solved_at: datetime,
) -> timedelta | None:
    """End the user's open test of an exercise as solved, if it was in time.

    Args:
        session: Session whose transaction the write joins.
        user_id: The owner.
        exercise_slug: The exercise that was solved.
        solved_at: When the accepted submit arrived. The limit may have passed since,
            while the code was judged.

    Returns:
        How long the test took, or None if no open test covers ``solved_at``.
    """
    started_at = session.scalar(
        statement=update(table=TimedRun)
        .where(
            TimedRun.user_id == user_id,
            TimedRun.exercise_slug == exercise_slug,
            TimedRun.finished_at.is_(other=None),
            TimedRun.started_at <= solved_at,
            _deadline() >= solved_at,
        )
        .values(
            outcome="solved",
            finished_at=solved_at,
        )
        .returning(TimedRun.started_at),
        execution_options={"synchronize_session": False},
    )
    return None if started_at is None else solved_at - started_at


def best_times(
    session: Session,
    user_id: int,
) -> dict[str, timedelta]:
    """Find the user's shortest solved test of every exercise.

    Args:
        session: Session to query with.
        user_id: The owner.

    Returns:
        Slug to the shortest time. Exercises with no solved test are absent.
    """
    rows = session.execute(
        statement=select(
            TimedRun.exercise_slug,
            func.min(
                type_coerce(
                    expression=TimedRun.finished_at - TimedRun.started_at,
                    type_=Interval,
                )
            ),
        )
        .where(
            TimedRun.user_id == user_id,
            TimedRun.outcome == "solved",
        )
        .group_by(TimedRun.exercise_slug)
    )
    return {slug: best for slug, best in rows}
