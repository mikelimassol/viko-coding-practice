"""Read and write rows in the attempts table."""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    func,
    select,
)
from sqlalchemy.orm import (
    Session,
    defer,
)

from repositories.models import Attempt


def create_attempt(
    session: Session,
    user_id: int,
    exercise_slug: str,
    kind: str,
    code: str,
    verdict: str,
    passed_count: int,
    total_count: int,
    sample_results: list[dict[str, Any]],
    hidden_summary: dict[str, Any] | None,
    duration_ms: int,
) -> Attempt:
    """Insert an attempt and flush it, loading its id and created_at.

    Args:
        session: Session whose transaction the insert joins.
        user_id: The owner.
        exercise_slug: The exercise's slug.
        kind: ``run`` or ``submit``.
        code: The code that was judged.
        verdict: The judge's overall result.
        passed_count: Cases that passed.
        total_count: Cases sent to the runner, including any not run.
        sample_results: Per-case sample details, as JSON.
        hidden_summary: Counts for the hidden cases, or None for a run.
        duration_ms: How long the cases ran for.

    Returns:
        The persisted attempt.

    Raises:
        sqlalchemy.exc.IntegrityError: If a CHECK constraint rejects the row.
    """
    attempt = Attempt(
        user_id=user_id,
        exercise_slug=exercise_slug,
        kind=kind,
        code=code,
        verdict=verdict,
        passed_count=passed_count,
        total_count=total_count,
        sample_results=sample_results,
        hidden_summary=hidden_summary,
        duration_ms=duration_ms,
    )
    session.add(instance=attempt)
    session.flush()
    session.refresh(instance=attempt)
    return attempt


def list_attempts(
    session: Session,
    user_id: int,
    exercise_slug: str | None,
    verdict: str | None,
    kind: str | None,
    before: int | None,
    limit: int,
) -> list[Attempt]:
    """List a user's attempts, newest first, without their code and results.

    Args:
        session: Session to query with.
        user_id: The owner.
        exercise_slug: Only this exercise's attempts, or None for all.
        verdict: Only attempts with this verdict, or None for all.
        kind: Only ``run`` or ``submit`` attempts, or None for both.
        before: Only attempts with a smaller id, or None for the newest.
        limit: The most rows to return.

    Returns:
        The attempts, newest first. Reading ``code``, ``sample_results`` or
        ``hidden_summary`` on one raises, because they are not loaded.
    """
    statement = (
        select(Attempt)
        .where(Attempt.user_id == user_id)
        .options(
            *(
                defer(
                    key=column,
                    raiseload=True,
                )
                for column in (
                    Attempt.code,
                    Attempt.sample_results,
                    Attempt.hidden_summary,
                )
            )
        )
    )
    if exercise_slug is not None:
        statement = statement.where(Attempt.exercise_slug == exercise_slug)
    if verdict is not None:
        statement = statement.where(Attempt.verdict == verdict)
    if kind is not None:
        statement = statement.where(Attempt.kind == kind)
    if before is not None:
        statement = statement.where(Attempt.id < before)
    return list(
        session.scalars(
            statement=statement.order_by(Attempt.id.desc()).limit(limit),
        )
    )


def get_attempt(
    session: Session,
    user_id: int,
    attempt_id: int,
) -> Attempt | None:
    """Find one of the user's attempts.

    Args:
        session: Session to query with.
        user_id: The owner.
        attempt_id: The attempt's id.

    Returns:
        The attempt, or None if it does not exist or belongs to someone else.
    """
    return session.scalars(
        statement=select(Attempt).where(
            Attempt.id == attempt_id,
            Attempt.user_id == user_id,
        )
    ).one_or_none()


def get_latest_attempt(
    session: Session,
    user_id: int,
    exercise_slug: str,
) -> Attempt | None:
    """Find the user's latest attempt at an exercise, a run or a submit.

    Args:
        session: Session to query with.
        user_id: The owner.
        exercise_slug: The exercise's slug.

    Returns:
        The attempt, or None if there is none.
    """
    return session.scalars(
        statement=select(Attempt)
        .where(
            Attempt.user_id == user_id,
            Attempt.exercise_slug == exercise_slug,
        )
        .order_by(Attempt.id.desc())
        .limit(1)
    ).one_or_none()


def slug_progress(
    session: Session,
    user_id: int,
) -> dict[str, bool]:
    """Tell, for every exercise the user has tried, whether they solved it.

    Args:
        session: Session to query with.
        user_id: The owner.

    Returns:
        Slug to whether an accepted submit exists. Untried slugs are absent.
    """
    solved = func.bool_or(
        (Attempt.kind == "submit") & (Attempt.verdict == "accepted"),
    )
    rows = session.execute(
        statement=select(Attempt.exercise_slug, solved)
        .where(Attempt.user_id == user_id)
        .group_by(Attempt.exercise_slug)
    )
    return {slug: bool(is_solved) for slug, is_solved in rows}


def count_submits(
    session: Session,
    user_id: int,
) -> int:
    """Count the user's submits, whatever their verdict.

    Args:
        session: Session to query with.
        user_id: The owner.

    Returns:
        The number of submits.
    """
    return session.scalars(
        statement=select(func.count())
        .select_from(Attempt)
        .where(
            Attempt.user_id == user_id,
            Attempt.kind == "submit",
        )
    ).one()


def accepted_submit_times(
    session: Session,
    user_id: int,
) -> list[datetime]:
    """Read when the user's accepted submits were made.

    Args:
        session: Session to query with.
        user_id: The owner.

    Returns:
        The times, in no particular order.
    """
    return list(
        session.scalars(
            statement=select(Attempt.created_at).where(
                Attempt.user_id == user_id,
                Attempt.kind == "submit",
                Attempt.verdict == "accepted",
            )
        )
    )
