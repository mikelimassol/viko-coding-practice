"""HTTP contract of the course route."""

import json
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from main import create_app
from services import attempts
from services.course import (
    FILE_NAME,
    LESSONS_DIR,
)
from tests.helpers import (
    LESSON,
    UNUSED_DATABASE_URL,
    write_exercise,
)


@pytest.fixture
def exercises_dir(tmp_path: Path) -> Path:
    """Two stack exercises in a one-chapter course."""
    root = tmp_path / "exercises"
    for slug, difficulty in (("brackets", "easy"), ("warmer", "medium")):
        write_exercise(
            root=root,
            slug=slug,
            pattern="stack",
            difficulty=difficulty,
        )
    (root / LESSONS_DIR).mkdir()
    (root / LESSONS_DIR / "stack.md").write_text(data=LESSON)
    (root / FILE_NAME).write_text(
        data=json.dumps(
            obj={
                "chapters": [
                    {
                        "pattern": "stack",
                        "title": "Stacks",
                        "exercises": ["brackets", "warmer"],
                    }
                ]
            }
        )
    )
    return root


@pytest.fixture
def app(
    frontend_export: Path,
    exercises_dir: Path,
) -> FastAPI:
    """The app with the course above."""
    return create_app(
        frontend_export=frontend_export,
        database_url=UNUSED_DATABASE_URL,
        exercises_dir=exercises_dir,
    )


def test_the_course_shows_chapters_lessons_progress_and_the_next_exercise(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[int] = []

    def statuses(
        session: object,
        user_id: int,
    ) -> dict[str, str]:
        """Record whose statuses were asked for, and answer one solved problem."""
        seen.append(user_id)
        return {"brackets": "solved"}

    monkeypatch.setattr(
        target=attempts,
        name="statuses",
        value=statuses,
    )
    response = client.get(url="/api/course")
    assert response.status_code == 200
    warmer = {
        "slug": "warmer",
        "title": "Echo",
        "difficulty": "medium",
        "status": "not_started",
    }
    assert response.json() == {
        "chapters": [
            {
                "pattern": "stack",
                "title": "Stacks",
                "lesson": LESSON,
                "exercises": [
                    {
                        "slug": "brackets",
                        "title": "Echo",
                        "difficulty": "easy",
                        "status": "solved",
                    },
                    warmer,
                ],
                "solved": 1,
            }
        ],
        "next": warmer,
    }
    assert seen == [1]
