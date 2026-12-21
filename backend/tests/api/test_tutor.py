"""HTTP contract of the tutor routes."""

import json
from datetime import UTC, datetime
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from exceptions import TutorFailedError
from services import tutor
from services.models import (
    TutorMessage,
    TutorSettings,
)

ASK = "/api/exercises/echo/tutor"
MESSAGES = "/api/exercises/echo/tutor/messages"
ON = TutorSettings(
    base_url="https://llm.example.com/v1",
    model="m",
    api_key="k",
)
OFF = ON.model_copy(update={"api_key": ""})
NOW = datetime(2026, 12, 21, tzinfo=UTC)


def _message(
    message_id: int,
    role: str,
    content: str,
) -> TutorMessage:
    return TutorMessage.model_validate(
        obj={
            "id": message_id,
            "role": role,
            "action": "hint",
            "content": content,
            "created_at": NOW,
        }
    )


@pytest.fixture
def tutor_on(app: FastAPI) -> None:
    """Configure the tutor with a key."""
    app.state.tutor_settings = ON


@pytest.fixture
def tutor_off(
    app: FastAPI,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Leave the tutor without a key, and fail the test if anything calls it."""
    app.state.tutor_settings = OFF

    def fail(**kwargs: Any) -> None:
        raise AssertionError("the tutor was called")

    for name in ("ask", "conversation", "clear", "_complete"):
        monkeypatch.setattr(
            target=tutor,
            name=name,
            value=fail,
        )


@pytest.mark.parametrize(
    argnames=("settings", "enabled"),
    argvalues=[(ON, True), (OFF, False)],
)
def test_status_says_whether_there_is_a_key(
    app: FastAPI,
    client: TestClient,
    signed_in: None,
    settings: TutorSettings,
    enabled: bool,
) -> None:
    app.state.tutor_settings = settings
    response = client.get(url="/api/tutor/status")
    assert response.status_code == 200
    assert response.json() == {"enabled": enabled}


@pytest.mark.parametrize(
    argnames=("method", "url", "body"),
    argvalues=[
        ("GET", MESSAGES, None),
        ("POST", ASK, {"action": "hint", "code": "x"}),
        ("DELETE", MESSAGES, None),
    ],
)
def test_every_route_is_503_without_a_key_and_calls_nothing(
    client: TestClient,
    signed_in: None,
    tutor_off: None,
    method: str,
    url: str,
    body: dict[str, str] | None,
) -> None:
    response = client.request(
        method=method,
        url=url,
        json=body,
    )
    assert response.status_code == 503
    assert "LLM_API_KEY" in response.json()["detail"]


def test_ask_passes_the_request_and_returns_both_messages(
    client: TestClient,
    signed_in: None,
    tutor_on: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen: list[dict[str, Any]] = []

    def fake(**kwargs: Any) -> list[TutorMessage]:
        seen.append(kwargs)
        return [
            _message(
                message_id=1,
                role="user",
                content="My answer.",
            ),
            _message(
                message_id=2,
                role="assistant",
                content="Good.",
            ),
        ]

    monkeypatch.setattr(
        target=tutor,
        name="ask",
        value=fake,
    )
    response = client.post(
        url=ASK,
        json={"action": "chat", "code": "x = 1", "message": "  My answer.  "},
    )
    assert response.status_code == 200
    assert response.json() == {
        "items": [
            {
                "id": 1,
                "role": "user",
                "action": "hint",
                "content": "My answer.",
                "createdAt": "2026-12-21T00:00:00Z",
            },
            {
                "id": 2,
                "role": "assistant",
                "action": "hint",
                "content": "Good.",
                "createdAt": "2026-12-21T00:00:00Z",
            },
        ]
    }
    assert seen[0]["settings"] == ON
    assert seen[0]["user_id"] == 1
    assert seen[0]["exercise"].meta.slug == "echo"
    assert (seen[0]["action"], seen[0]["code"]) == ("chat", "x = 1")
    assert seen[0]["message"] == "My answer."


def test_a_provider_failure_is_502_with_its_reason(
    client: TestClient,
    signed_in: None,
    tutor_on: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake(**kwargs: Any) -> None:
        raise TutorFailedError(reason="the provider refused LLM_API_KEY")

    monkeypatch.setattr(
        target=tutor,
        name="ask",
        value=fake,
    )
    response = client.post(
        url=ASK,
        json={"action": "hint", "code": "x"},
    )
    assert response.status_code == 502
    assert response.json() == {
        "detail": "The AI tutor failed: the provider refused LLM_API_KEY. Try again."
    }


@pytest.mark.parametrize(
    argnames="body",
    argvalues=[
        {"action": "chat", "code": "x"},
        {"action": "chat", "code": "x", "message": "   "},
        {"action": "chat", "code": "x", "message": "a" * 4001},
        {"action": "chat", "code": "x", "message": "\ud800"},
        {"action": "hint", "code": "x", "message": "Also this."},
        {"action": "explain", "code": "x"},
        {"action": "hint", "code": "x" * 20_481},
        {"action": "hint"},
    ],
    ids=[
        "chat-without-message",
        "blank-message",
        "long-message",
        "lone-surrogate",
        "message-with-a-button",
        "unknown-action",
        "long-code",
        "no-code",
    ],
)
def test_bad_requests_are_422_without_echoing_the_input(
    client: TestClient,
    signed_in: None,
    tutor_on: None,
    body: dict[str, str],
) -> None:
    response = client.post(
        url=ASK,
        # ASCII JSON: a lone surrogate travels as an escape, as a browser sends it.
        content=json.dumps(obj=body),
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 422
    for problem in response.json()["detail"]:
        assert "input" not in problem


def test_a_message_of_4000_characters_is_accepted(
    client: TestClient,
    signed_in: None,
    tutor_on: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        target=tutor,
        name="ask",
        value=lambda **kwargs: [],
    )
    response = client.post(
        url=ASK,
        json={"action": "chat", "code": "x", "message": "a" * 4000},
    )
    assert response.status_code == 200


def test_messages_and_clear_go_to_the_signed_in_user(
    client: TestClient,
    signed_in: None,
    tutor_on: None,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[tuple[str, int, str]] = []

    def conversation(
        session: object,
        user_id: int,
        slug: str,
    ) -> list[TutorMessage]:
        calls.append(("read", user_id, slug))
        return [
            _message(
                message_id=1,
                role="user",
                content="Hi.",
            )
        ]

    def clear(
        session: object,
        user_id: int,
        slug: str,
    ) -> None:
        calls.append(("clear", user_id, slug))

    monkeypatch.setattr(
        target=tutor,
        name="conversation",
        value=conversation,
    )
    monkeypatch.setattr(
        target=tutor,
        name="clear",
        value=clear,
    )
    listed = client.get(url=MESSAGES)
    assert listed.status_code == 200
    assert [item["content"] for item in listed.json()["items"]] == ["Hi."]
    cleared = client.delete(url=MESSAGES)
    assert cleared.status_code == 204
    assert cleared.content == b""
    assert calls == [("read", 1, "echo"), ("clear", 1, "echo")]


@pytest.mark.parametrize(
    argnames=("method", "url"),
    argvalues=[
        ("GET", "/api/exercises/nope/tutor/messages"),
        ("POST", "/api/exercises/nope/tutor"),
        ("DELETE", "/api/exercises/nope/tutor/messages"),
    ],
)
def test_an_unknown_exercise_is_404(
    client: TestClient,
    signed_in: None,
    tutor_on: None,
    method: str,
    url: str,
) -> None:
    response = client.request(
        method=method,
        url=url,
        json={"action": "hint", "code": "x"},
    )
    assert response.status_code == 404
