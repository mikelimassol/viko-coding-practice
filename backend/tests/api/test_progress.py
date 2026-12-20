"""HTTP contract of the progress route."""

from zoneinfo import ZoneInfo

import pytest
from fastapi.testclient import TestClient

from services import progress
from services.models import Progress


def test_progress_passes_the_time_zone_and_returns_the_summary(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: dict[str, object] = {}

    def fake(
        session: object,
        catalog: object,
        user_id: int,
        time_zone: ZoneInfo,
    ) -> Progress:
        seen.update(
            user_id=user_id,
            time_zone=time_zone,
        )
        return Progress(
            solved_by_difficulty={"easy": 1, "medium": 0, "hard": 0},
            total_by_difficulty={"easy": 3, "medium": 2, "hard": 1},
            submits=4,
            streak_days=2,
        )

    monkeypatch.setattr(progress, "get_progress", fake)
    response = client.get(
        url="/api/progress",
        params={"tz": "Europe/Nicosia"},
    )
    assert response.json() == {
        "solvedByDifficulty": {"easy": 1, "medium": 0, "hard": 0},
        "totalByDifficulty": {"easy": 3, "medium": 2, "hard": 1},
        "submits": 4,
        "streakDays": 2,
    }
    assert seen == {"user_id": 1, "time_zone": ZoneInfo(key="Europe/Nicosia")}


@pytest.mark.parametrize("zone", ["Mars/Olympus", "../../etc/passwd", "", "a\0b"])
def test_invalid_time_zone_is_422(
    client: TestClient,
    signed_in: None,
    zone: str,
) -> None:
    response = client.get(
        url="/api/progress",
        params={"tz": zone},
    )
    assert response.status_code == 422


def test_missing_time_zone_is_422(
    client: TestClient,
    signed_in: None,
) -> None:
    assert client.get(url="/api/progress").status_code == 422
