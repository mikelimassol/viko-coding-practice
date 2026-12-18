"""Read and write rows in the drafts table."""

from datetime import datetime

from sqlalchemy import (
    func,
    select,
)
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from repositories.models import Draft


def upsert_draft(
    session: Session,
    user_id: int,
    exercise_slug: str,
    code: str,
    received_at: datetime | None = None,
) -> None:
    """Save the editor contents, replacing the user's earlier draft.

    With ``received_at``, a draft saved after that time is newer and is kept.

    Args:
        session: Session whose transaction the write joins.
        user_id: The owner.
        exercise_slug: The exercise's slug.
        code: The code to keep.
        received_at: When the code reached the server, stored as ``updated_at``. None
            means now, and replaces whatever draft there is.
    """
    statement = insert(table=Draft).values(
        user_id=user_id,
        exercise_slug=exercise_slug,
        code=code,
        updated_at=func.now() if received_at is None else received_at,
    )
    session.execute(
        statement=statement.on_conflict_do_update(
            index_elements=[Draft.user_id, Draft.exercise_slug],
            set_={
                "code": statement.excluded.code,
                "updated_at": statement.excluded.updated_at,
            },
            where=None if received_at is None else Draft.updated_at <= received_at,
        )
    )


def get_draft(
    session: Session,
    user_id: int,
    exercise_slug: str,
) -> str | None:
    """Find the user's draft for an exercise.

    Args:
        session: Session to query with.
        user_id: The owner.
        exercise_slug: The exercise's slug.

    Returns:
        The saved code, or None if there is no draft.
    """
    return session.scalar(
        statement=select(Draft.code).where(
            Draft.user_id == user_id,
            Draft.exercise_slug == exercise_slug,
        )
    )
