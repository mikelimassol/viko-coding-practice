"""Start, read and end timed tests, and find the best times."""

from datetime import (
    datetime,
    timedelta,
)

from sqlalchemy.orm import Session

from exceptions import (
    ExerciseNotFoundError,
    TimedRunOpenError,
)
from repositories import timed_run as timed_run_repository
from repositories.database import current_time
from repositories.models import TimedRun
from services.catalog import Catalog
from services.models import (
    Exercise,
    OpenTimedRun,
)


def _open_run(
    session: Session,
    row: TimedRun,
    exercise: Exercise,
) -> OpenTimedRun:
    """Describe an open test, with the time left by the database's clock.

    Args:
        session: Session to query with.
        row: The stored test.
        exercise: Its exercise.

    Returns:
        The test.
    """
    limit = timedelta(seconds=row.time_limit_seconds)
    left = row.started_at + limit - current_time(session=session)
    return OpenTimedRun(
        slug=row.exercise_slug,
        title=exercise.meta.title,
        time_limit_seconds=row.time_limit_seconds,
        remaining_ms=left // timedelta(milliseconds=1),
    )


def _is_known(
    catalog: Catalog,
    slug: str,
) -> bool:
    """Say whether an exercise is still in the catalog.

    Args:
        catalog: The loaded exercises.
        slug: The exercise's slug.

    Returns:
        False if it was removed.
    """
    try:
        catalog.get(slug=slug)
    except ExerciseNotFoundError:
        return False
    return True


def start(
    session: Session,
    catalog: Catalog,
    user_id: int,
    exercise: Exercise,
    time_limit_seconds: int,
) -> OpenTimedRun:
    """Start a timed test.

    Args:
        session: Session whose transaction the write joins.
        catalog: The loaded exercises.
        user_id: The signed-in user.
        exercise: The exercise.
        time_limit_seconds: The limit the user chose.

    Returns:
        The new test.

    Raises:
        TimedRunOpenError: If another test is still open.
    """
    open_row = timed_run_repository.get_open_timed_run(
        session=session,
        user_id=user_id,
    )
    # A test of a removed exercise is shown nowhere, so the user could not end it.
    stranded = open_row is not None and not _is_known(
        catalog=catalog,
        slug=open_row.exercise_slug,
    )
    timed_run_repository.close_timed_run(
        session=session,
        user_id=user_id,
        only_overdue=not stranded,
    )
    row = timed_run_repository.create_timed_run(
        session=session,
        user_id=user_id,
        exercise_slug=exercise.meta.slug,
        time_limit_seconds=time_limit_seconds,
    )
    if row is None:
        raise TimedRunOpenError
    return _open_run(
        session=session,
        row=row,
        exercise=exercise,
    )


def get_open(
    session: Session,
    catalog: Catalog,
    user_id: int,
) -> OpenTimedRun | None:
    """Read the user's open test.

    Reading never ends a test whose limit has passed, because a submit that arrived in
    time may still be with the judge.

    Args:
        session: Session to query with.
        catalog: The loaded exercises.
        user_id: The signed-in user.

    Returns:
        The test, or None if there is none, its limit has passed, or its exercise was
        removed.
    """
    row = timed_run_repository.get_open_timed_run(
        session=session,
        user_id=user_id,
    )
    if row is None:
        return None
    try:
        exercise = catalog.get(slug=row.exercise_slug)
    except ExerciseNotFoundError:
        return None
    return _open_run(
        session=session,
        row=row,
        exercise=exercise,
    )


def end(
    session: Session,
    user_id: int,
) -> None:
    """End the user's open test as not finished; with none open, do nothing.

    Args:
        session: Session whose transaction the write joins.
        user_id: The signed-in user.
    """
    timed_run_repository.close_timed_run(
        session=session,
        user_id=user_id,
    )


def solve(
    session: Session,
    user_id: int,
    slug: str,
    solved_at: datetime,
) -> int | None:
    """End the open test of an exercise as solved, if the submit was in time.

    Args:
        session: Session whose transaction the write joins.
        user_id: The signed-in user.
        slug: The exercise that was solved.
        solved_at: When the accepted submit arrived.

    Returns:
        The whole seconds it took, or None if this solved no test.
    """
    took = timed_run_repository.solve_timed_run(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
        solved_at=solved_at,
    )
    return None if took is None else int(took.total_seconds())


def best_times(
    session: Session,
    user_id: int,
) -> dict[str, int]:
    """Find the user's best time for every exercise.

    Args:
        session: Session to query with.
        user_id: The signed-in user.

    Returns:
        Slug to whole seconds. Exercises with no solved test are absent.
    """
    return {
        slug: int(best.total_seconds())
        for slug, best in timed_run_repository.best_times(
            session=session,
            user_id=user_id,
        ).items()
    }
