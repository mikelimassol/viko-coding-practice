"""Read and write rows in the drafts table."""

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
) -> None:
    """Save the editor contents, replacing the user's earlier draft.

    Args:
        session: Session whose transaction the write joins.
        user_id: The owner.
        exercise_slug: The exercise's slug.
        code: The code to keep.
    """
    statement = insert(table=Draft).values(
        user_id=user_id,
        exercise_slug=exercise_slug,
        code=code,
    )
    session.execute(
        statement=statement.on_conflict_do_update(
            index_elements=[Draft.user_id, Draft.exercise_slug],
            set_={
                "code": statement.excluded.code,
                "updated_at": func.now(),
            },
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
