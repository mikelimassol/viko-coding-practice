"""Summarise what a user has solved."""

from collections import Counter
from collections.abc import Iterable
from datetime import (
    date,
    timedelta,
)
from typing import get_args
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from repositories import attempt as attempt_repository
from repositories.database import current_time
from services import attempts
from services.catalog import Catalog
from services.models import (
    Difficulty,
    Exercise,
    Progress,
)


def streak(
    days: set[date],
    today: date,
) -> int:
    """Count the consecutive days that end today or yesterday.

    Args:
        days: The days with an accepted submit.
        today: The current day, in the same time zone.

    Returns:
        The length of the streak. A day without one yet does not end it until
        tomorrow.
    """
    day = today if today in days else today - timedelta(days=1)
    length = 0
    while day in days:
        length += 1
        day -= timedelta(days=1)
    return length


def _by_difficulty(exercises: Iterable[Exercise]) -> dict[Difficulty, int]:
    """Count exercises per difficulty.

    Args:
        exercises: The exercises to count.

    Returns:
        Every difficulty, easiest first, with its count.
    """
    counts = Counter(exercise.meta.difficulty for exercise in exercises)
    return {difficulty: counts[difficulty] for difficulty in get_args(Difficulty)}


def get_progress(
    session: Session,
    catalog: Catalog,
    user_id: int,
    time_zone: ZoneInfo,
) -> Progress:
    """Summarise what the user has solved.

    Args:
        session: Session to query with.
        catalog: The loaded exercises.
        user_id: The signed-in user.
        time_zone: Where the user is, which decides when a day starts.

    Returns:
        The summary. Solved exercises that have been removed are not counted.
    """
    statuses = attempts.statuses(
        session=session,
        user_id=user_id,
    )
    exercises = catalog.all()
    times = attempt_repository.accepted_submit_times(
        session=session,
        user_id=user_id,
    )
    return Progress(
        solved_by_difficulty=_by_difficulty(
            exercises=(
                exercise
                for exercise in exercises
                if statuses.get(exercise.meta.slug) == "solved"
            )
        ),
        total_by_difficulty=_by_difficulty(exercises=exercises),
        submits=attempt_repository.count_submits(
            session=session,
            user_id=user_id,
        ),
        streak_days=streak(
            days={time.astimezone(tz=time_zone).date() for time in times},
            today=current_time(session=session).astimezone(tz=time_zone).date(),
        ),
    )
