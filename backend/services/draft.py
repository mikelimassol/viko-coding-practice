"""Save and read the latest editor contents per user and exercise."""

from sqlalchemy.orm import Session

from repositories import draft as draft_repository
from services.text import replace_nul


def save_draft(
    session: Session,
    user_id: int,
    slug: str,
    code: str,
) -> None:
    """Save the editor contents.

    Args:
        session: Session whose transaction the write joins.
        user_id: The signed-in user.
        slug: The exercise's slug.
        code: The code to keep.
    """
    draft_repository.upsert_draft(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
        code=replace_nul(value=code),
    )


def get_draft(
    session: Session,
    user_id: int,
    slug: str,
) -> str | None:
    """Read the user's draft.

    Args:
        session: Session to query with.
        user_id: The signed-in user.
        slug: The exercise's slug.

    Returns:
        The saved code, or None if there is no draft.
    """
    return draft_repository.get_draft(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
    )
