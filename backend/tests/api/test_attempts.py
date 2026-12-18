"""HTTP contract of the attempts routes that needs no database."""

import pytest
from fastapi.testclient import TestClient

from exceptions import AttemptNotFoundError
from services import attempts
from services.models import AttemptPage


def test_attempt_limit_over_50_is_422(
    client: TestClient,
    signed_in: None,
) -> None:
    assert client.get(url="/api/attempts", params={"limit": 51}).status_code == 422
    assert client.get(url="/api/attempts", params={"limit": 0}).status_code == 422


def test_list_passes_filters_and_returns_next_before_unchanged(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: dict[str, object] = {}

    def fake(
        session: object,
        catalog: object,
        user_id: int,
        slug: str | None,
        before: int | None,
        limit: int,
    ) -> AttemptPage:
        seen.update(user_id=user_id, slug=slug, before=before, limit=limit)
        return AttemptPage(items=[], next_before=7)

    monkeypatch.setattr(attempts, "list_attempts", fake)
    response = client.get(url="/api/attempts", params={"slug": "echo", "before": 9})
    assert response.json() == {"items": [], "nextBefore": 7}
    assert seen == {"user_id": 1, "slug": "echo", "before": 9, "limit": 20}


def test_missing_attempt_is_404(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake(session: object, catalog: object, user_id: int, attempt_id: int) -> None:
        raise AttemptNotFoundError(attempt_id)

    monkeypatch.setattr(attempts, "get_attempt", fake)
    assert client.get(url="/api/attempts/5").status_code == 404
