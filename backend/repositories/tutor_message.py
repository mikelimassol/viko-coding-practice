"""Read and write rows in the tutor_messages table."""

from sqlalchemy import (
    delete,
    select,
)
from sqlalchemy.orm import Session

from repositories.models import TutorMessage


def create_tutor_message(
    session: Session,
    user_id: int,
    exercise_slug: str,
    role: str,
    action: str,
    content: str,
) -> TutorMessage:
    """Insert a message and flush it, loading its id and created_at.

    Args:
        session: Session whose transaction the insert joins.
        user_id: The owner.
        exercise_slug: The exercise's slug.
        role: ``user`` or ``assistant``.
        action: The tutor action the message belongs to.
        content: The message text.

    Returns:
        The persisted message.

    Raises:
        sqlalchemy.exc.IntegrityError: If a CHECK constraint rejects the row.
    """
    message = TutorMessage(
        user_id=user_id,
        exercise_slug=exercise_slug,
        role=role,
        action=action,
        content=content,
    )
    session.add(instance=message)
    session.flush()
    session.refresh(instance=message)
    return message


def list_tutor_messages(
    session: Session,
    user_id: int,
    exercise_slug: str,
) -> list[TutorMessage]:
    """List a user's conversation about an exercise.

    Args:
        session: Session to query with.
        user_id: The owner.
        exercise_slug: The exercise's slug.

    Returns:
        The messages, oldest first.
    """
    return list(
        session.scalars(
            statement=select(TutorMessage)
            .where(
                TutorMessage.user_id == user_id,
                TutorMessage.exercise_slug == exercise_slug,
            )
            .order_by(TutorMessage.id)
        )
    )


def delete_tutor_messages(
    session: Session,
    user_id: int,
    exercise_slug: str,
) -> None:
    """Delete a user's conversation about an exercise.

    Args:
        session: Session whose transaction the delete joins.
        user_id: The owner.
        exercise_slug: The exercise's slug.
    """
    session.execute(
        statement=delete(table=TutorMessage).where(
            TutorMessage.user_id == user_id,
            TutorMessage.exercise_slug == exercise_slug,
        )
    )
