"""The tutor's settings, and how a provider's answers and errors are handled."""

from types import SimpleNamespace
from typing import Any

import httpx2
import litellm
import openai
import pytest

from exceptions import TutorFailedError
from services import tutor
from services.models import TutorSettings

SETTINGS = TutorSettings(
    base_url="https://llm.example.com/v1",
    model="some-model",
    api_key="secret-key-3f9a",
)
MESSAGES: list[Any] = [{"role": "user", "content": "Hello"}]
_REQUEST = httpx2.Request(
    method="POST",
    url="https://llm.example.com/v1",
)


def _answer(choices: list[Any]) -> Any:
    return SimpleNamespace(choices=choices)


def _choice(content: str | None) -> Any:
    return SimpleNamespace(message=SimpleNamespace(content=content))


def _complete() -> str:
    return tutor._complete(
        settings=SETTINGS,
        messages=MESSAGES,
    )


def _status_error(
    error_type: type[openai.APIStatusError],
    status_code: int,
) -> Exception:
    return error_type(
        message="Bad key secret-key-3f9a",
        response=httpx2.Response(
            status_code=status_code,
            request=_REQUEST,
        ),
        body=None,
    )


def test_settings_default_to_openai_and_are_off_without_a_key() -> None:
    settings = tutor.read_settings(environment={"LLM_API_KEY": "  "})
    assert settings.base_url == tutor.DEFAULT_BASE_URL
    assert settings.model == tutor.DEFAULT_MODEL
    assert not settings.enabled


def test_settings_come_from_the_environment_and_hide_the_key() -> None:
    settings = tutor.read_settings(
        environment={
            "LLM_BASE_URL": "https://openrouter.ai/api/v1",
            "LLM_MODEL": "openai/gpt-6-luna",
            "LLM_API_KEY": "secret-key-3f9a",
        }
    )
    assert settings.enabled
    assert settings.model == "openai/gpt-6-luna"
    assert "secret-key-3f9a" not in repr(settings)


def test_complete_calls_the_provider_through_litellm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    calls: list[dict[str, Any]] = []

    def fake(**kwargs: Any) -> Any:
        calls.append(kwargs)
        return _answer(choices=[_choice(content="A hint.")])

    monkeypatch.setattr(
        target=litellm,
        name="completion",
        value=fake,
    )
    assert _complete() == "A hint."
    assert calls == [
        {
            "model": "openai/some-model",
            "api_base": SETTINGS.base_url,
            "api_key": SETTINGS.api_key,
            "messages": MESSAGES,
            "reasoning_effort": "low",
            "timeout": tutor.TIMEOUT_SECONDS,
            "max_retries": 1,
        }
    ]


@pytest.mark.parametrize(
    argnames="choices",
    argvalues=[
        [],
        None,
        [SimpleNamespace(message=None)],
        [_choice(content=None)],
        [_choice(content="")],
        [_choice(content="  \n")],
    ],
    ids=["no-choices", "null-choices", "no-message", "null", "empty", "blank"],
)
def test_an_empty_answer_is_a_failure(
    monkeypatch: pytest.MonkeyPatch,
    choices: list[Any] | None,
) -> None:
    monkeypatch.setattr(
        target=litellm,
        name="completion",
        value=lambda **kwargs: _answer(choices=choices),  # type: ignore[arg-type]
    )
    with pytest.raises(
        expected_exception=TutorFailedError,
        match="answer was empty",
    ):
        _complete()


@pytest.mark.parametrize(
    argnames=("error", "reason"),
    argvalues=[
        (
            _status_error(
                error_type=openai.AuthenticationError,
                status_code=401,
            ),
            "refused LLM_API_KEY",
        ),
        (
            _status_error(
                error_type=openai.PermissionDeniedError,
                status_code=403,
            ),
            "refused LLM_API_KEY",
        ),
        (
            _status_error(
                error_type=openai.NotFoundError,
                status_code=404,
            ),
            "doesn't know LLM_MODEL",
        ),
        (
            _status_error(
                error_type=openai.BadRequestError,
                status_code=400,
            ),
            "check that LLM_MODEL is right",
        ),
        (
            _status_error(
                error_type=openai.RateLimitError,
                status_code=429,
            ),
            "rate limit or credit",
        ),
        (
            _status_error(
                error_type=openai.InternalServerError,
                status_code=500,
            ),
            "returned an error",
        ),
        (openai.APITimeoutError(request=_REQUEST), "didn't answer in time"),
        (openai.APIConnectionError(request=_REQUEST), "returned an error"),
    ],
)
def test_provider_errors_say_what_to_check_without_repeating_them(
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    error: Exception,
    reason: str,
) -> None:
    def fake(**kwargs: Any) -> Any:
        raise error

    monkeypatch.setattr(
        target=litellm,
        name="completion",
        value=fake,
    )
    with pytest.raises(expected_exception=TutorFailedError) as raised:
        _complete()
    assert reason in str(raised.value)
    assert "secret-key-3f9a" not in str(raised.value)
    assert "secret-key-3f9a" not in caplog.text
