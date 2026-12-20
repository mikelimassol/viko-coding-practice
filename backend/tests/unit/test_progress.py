"""Counting a streak of days."""

from datetime import (
    date,
    timedelta,
)

import pytest

from services.progress import streak

TODAY = date(
    year=2026,
    month=3,
    day=1,
)


@pytest.mark.parametrize(
    ("days_ago", "expected"),
    [
        ([], 0),
        ([0], 1),
        ([1], 1),
        ([2], 0),
        ([0, 1, 2], 3),
        ([1, 2, 3], 3),
        ([0, 2, 3], 1),
        ([0, 1, 3], 2),
    ],
)
def test_streak_ends_today_or_yesterday(
    days_ago: list[int],
    expected: int,
) -> None:
    days = {TODAY - timedelta(days=ago) for ago in days_ago}
    assert (
        streak(
            days=days,
            today=TODAY,
        )
        == expected
    )
