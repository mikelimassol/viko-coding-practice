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
    assert (
        client.get(
            url="/api/attempts",
            params={"limit": 51},
        ).status_code
        == 422
    )
    assert (
        client.get(
            url="/api/attempts",
            params={"limit": 0},
        ).status_code
        == 422
    )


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
        verdict: str | None,
        kind: str | None,
        before: int | None,
        limit: int,
    ) -> AttemptPage:
        seen.update(
            user_id=user_id,
            slug=slug,
            verdict=verdict,
            kind=kind,
            before=before,
            limit=limit,
        )
        return AttemptPage(
            items=[],
            next_before=7,
        )

    monkeypatch.setattr(attempts, "list_attempts", fake)
    response = client.get(
        url="/api/attempts",
        params={
            "slug": "echo",
            "verdict": "timeout",
            "kind": "submit",
            "before": 9,
        },
    )
    assert response.json() == {"items": [], "nextBefore": 7}
    assert seen == {
        "user_id": 1,
        "slug": "echo",
        "verdict": "timeout",
        "kind": "submit",
        "before": 9,
        "limit": 20,
    }


@pytest.mark.parametrize(
    "params",
    [
        {"verdict": "nope"},
        {"verdict": ""},
        {"kind": "all"},
    ],
)
def test_unknown_verdict_or_kind_is_422(
    client: TestClient,
    signed_in: None,
    params: dict[str, str],
) -> None:
    response = client.get(
        url="/api/attempts",
        params=params,
    )
    assert response.status_code == 422


def test_missing_attempt_is_404(
    client: TestClient,
    signed_in: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake(
        session: object,
        catalog: object,
        user_id: int,
        attempt_id: int,
    ) -> None:
        raise AttemptNotFoundError(attempt_id)

    monkeypatch.setattr(attempts, "get_attempt", fake)
    assert client.get(url="/api/attempts/5").status_code == 404


@pytest.mark.parametrize("value", [0, -1, 2**31, 10**30])
def test_ids_outside_the_column_range_are_422(
    client: TestClient,
    signed_in: None,
    value: int,
) -> None:
    listed = client.get(
        url="/api/attempts",
        params={"before": value},
    )
    assert listed.status_code == 422
    assert client.get(url=f"/api/attempts/{value}").status_code == 422


@pytest.mark.parametrize("slug", ["nope", "echo\0"])
def test_unknown_slug_lists_nothing_without_a_query(
    client: TestClient,
    signed_in: None,
    slug: str,
) -> None:
    # The app's database URL answers nothing, so any query would fail.
    response = client.get(
        url="/api/attempts",
        params={"slug": slug},
    )
    assert response.status_code == 200
    assert response.json() == {"items": [], "nextBefore": None}
