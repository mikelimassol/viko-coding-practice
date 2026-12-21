"""The AI tutor: its settings, its conversations and the calls to the provider."""

import logging
from collections.abc import Mapping

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from exceptions import TutorFailedError
from repositories import (
    attempt as attempt_repository,
    tutor_message as tutor_message_repository,
)
from repositories.database import session_scope
from services.models import (
    ChatMessage,
    Exercise,
    TutorAction,
    TutorAttempt,
    TutorMessage,
    TutorSettings,
)
from services.syntax import check_syntax
from services.text import replace_nul
from services.tutor_context import (
    attempt_text,
    problem_text,
)
from services.tutor_prompts import (
    BUTTON_MESSAGES,
    system_prompt,
)

logger = logging.getLogger(__name__)

DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_MODEL = "gpt-6-luna"

# How much of the conversation goes with each request.
HISTORY_MESSAGES = 30

# Per try, and there is one retry.
TIMEOUT_SECONDS = 60


def read_settings(environment: Mapping[str, str]) -> TutorSettings:
    """Read the ``LLM_*`` variables.

    Args:
        environment: The environment variables.

    Returns:
        The settings. Without ``LLM_API_KEY``, the tutor is off.
    """
    return TutorSettings(
        base_url=environment.get("LLM_BASE_URL") or DEFAULT_BASE_URL,
        model=environment.get("LLM_MODEL") or DEFAULT_MODEL,
        api_key=environment.get(
            "LLM_API_KEY",
            "",
        ).strip(),
    )


def _complete(
    settings: TutorSettings,
    messages: list[ChatMessage],
) -> str:
    """Ask the provider for the next message. Tests stub this function.

    Args:
        settings: The provider, model and key.
        messages: The conversation, instructions first.

    Returns:
        The provider's answer.

    Raises:
        TutorFailedError: If the provider fails, or its answer is empty.
    """
    # Imported here, because LiteLLM takes seconds to load and only the tutor needs it.
    import litellm
    import openai

    # Without this, LiteLLM prints its own help text for every error.
    litellm.suppress_debug_info = True
    try:
        response = litellm.completion(
            model=f"openai/{settings.model}",
            api_base=settings.base_url,
            api_key=settings.api_key,
            messages=messages,
            reasoning_effort="low",
            timeout=TIMEOUT_SECONDS,
            max_retries=1,
        )
    except openai.OpenAIError as error:
        # The type only: a provider's message can repeat parts of the request.
        logger.warning(
            "The LLM provider failed: %s",
            type(error).__name__,
        )
        reason = "the provider returned an error"
        refused = (openai.AuthenticationError, openai.PermissionDeniedError)
        if isinstance(error, refused):
            reason = "the provider refused LLM_API_KEY"
        elif isinstance(error, openai.NotFoundError):
            reason = "the provider doesn't know LLM_MODEL"
        elif isinstance(error, openai.BadRequestError):
            # Most often a model that takes no reasoning_effort.
            reason = "the provider refused the request; check that LLM_MODEL is right"
        elif isinstance(error, openai.RateLimitError):
            reason = "the provider's rate limit or credit is used up"
        elif isinstance(error, openai.APITimeoutError):
            reason = "the provider didn't answer in time"
        raise TutorFailedError(reason=reason) from error
    # Some OpenAI-compatible providers answer with no choice or no message.
    choices = response.choices or []
    message = choices[0].message if choices else None
    answer = message.content if message is not None else None
    if not isinstance(answer, str) or not answer.strip():
        raise TutorFailedError(reason="the provider's answer was empty")
    return answer


def _latest_attempt(
    session: Session,
    user_id: int,
    slug: str,
) -> TutorAttempt | None:
    """Read what the tutor may know of the user's latest attempt.

    Args:
        session: Session to query with.
        user_id: The signed-in user.
        slug: The exercise's slug.

    Returns:
        Its code and sample results, without any trace of the hidden cases, or None
        if there is no attempt.
    """
    row = attempt_repository.get_latest_attempt(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
    )
    if row is None:
        return None
    return TutorAttempt.model_validate(
        obj={
            "code": row.code,
            "has_syntax_error": row.verdict == "syntax_error",
            "sample_results": row.sample_results,
        }
    )


def conversation(
    session: Session,
    user_id: int,
    slug: str,
) -> list[TutorMessage]:
    """Read the user's conversation about an exercise.

    Args:
        session: Session to query with.
        user_id: The signed-in user.
        slug: The exercise's slug.

    Returns:
        The messages, oldest first.
    """
    return [
        TutorMessage.model_validate(
            obj=row,
            from_attributes=True,
        )
        for row in tutor_message_repository.list_tutor_messages(
            session=session,
            user_id=user_id,
            exercise_slug=slug,
        )
    ]


def clear(
    session: Session,
    user_id: int,
    slug: str,
) -> None:
    """Delete the user's conversation about an exercise.

    Args:
        session: Session whose transaction the delete joins.
        user_id: The signed-in user.
        slug: The exercise's slug.
    """
    tutor_message_repository.delete_tutor_messages(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
    )


def build_messages(
    exercise: Exercise,
    action: TutorAction,
    code: str,
    message: str,
    attempt: TutorAttempt | None,
    history: list[TutorMessage],
) -> list[ChatMessage]:
    """Build the request to the provider. Nothing else is ever sent.

    Args:
        exercise: The exercise.
        action: What the user asked for.
        code: The code in the editor.
        message: The user's message.
        attempt: Their latest attempt, if any.
        history: The whole conversation so far.

    Returns:
        The instructions with the problem, the latest messages, and the new message
        with the code and results.
    """
    instructions = system_prompt(
        action=action,
        in_mock_interview=any(item.action == "mock" for item in history),
    )
    context = attempt_text(
        code=code,
        attempt=attempt,
    )
    return [
        ChatMessage(
            role="system",
            content=f"{instructions}\n{problem_text(exercise=exercise)}",
        ),
        *(
            ChatMessage(
                role=item.role,
                content=item.content,
            )
            for item in history[-HISTORY_MESSAGES:]
        ),
        ChatMessage(
            role="user",
            content=f"{message}\n\n{context}",
        ),
    ]


def ask(
    engine: Engine,
    settings: TutorSettings,
    user_id: int,
    exercise: Exercise,
    action: TutorAction,
    code: str,
    message: str | None,
) -> list[TutorMessage]:
    """Send a message to the tutor, then save it with the answer.

    No database session is open while the provider works.

    Args:
        engine: Engine of the application database.
        settings: The provider, model and key.
        user_id: The signed-in user.
        exercise: The exercise.
        action: What the user asked for.
        code: The code in the editor.
        message: The chat message, or None for the other actions.

    Returns:
        The user's message and the answer.

    Raises:
        TutorFailedError: If the provider fails; nothing is saved.
    """
    slug = exercise.meta.slug
    # replace_nul returns Any, because it also takes JSON documents.
    text: str = replace_nul(value=message or BUTTON_MESSAGES[action])
    with session_scope(engine=engine) as session:
        history = conversation(
            session=session,
            user_id=user_id,
            slug=slug,
        )
        attempt = _latest_attempt(
            session=session,
            user_id=user_id,
            slug=slug,
        )
    if attempt is not None and attempt.has_syntax_error:
        # Worked out again, as for the history, after the session has closed.
        attempt = attempt.model_copy(
            update={"syntax_error": check_syntax(code=attempt.code)}
        )
    answer = _complete(
        settings=settings,
        messages=build_messages(
            exercise=exercise,
            action=action,
            # As stored with an attempt, so that the two can be compared.
            code=replace_nul(value=code),
            message=text,
            attempt=attempt,
            history=history,
        ),
    )
    with session_scope(engine=engine) as session:
        rows = [
            tutor_message_repository.create_tutor_message(
                session=session,
                user_id=user_id,
                exercise_slug=slug,
                role=role,
                action=action,
                content=content,
            )
            for role, content in (
                ("user", text),
                ("assistant", replace_nul(value=answer)),
            )
        ]
        return [
            TutorMessage.model_validate(
                obj=row,
                from_attributes=True,
            )
            for row in rows
        ]
