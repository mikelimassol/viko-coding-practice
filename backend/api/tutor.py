"""Talk to the AI tutor about an exercise."""

from fastapi import (
    APIRouter,
    HTTPException,
    Response,
    status,
)

from api.dependencies import (
    CurrentUser,
    DbSession,
    EnabledTutorDep,
    EngineDep,
    ExerciseDep,
    TutorSettingsDep,
)
from api.schemas import (
    TutorMessageResponse,
    TutorMessagesResponse,
    TutorRequest,
    TutorStatusResponse,
)
from exceptions import TutorFailedError
from services import tutor
from services.models import TutorMessage

router = APIRouter()


def _response(messages: list[TutorMessage]) -> TutorMessagesResponse:
    """Wrap messages for the API.

    Args:
        messages: The messages.

    Returns:
        The response.
    """
    return TutorMessagesResponse(
        items=[
            TutorMessageResponse.model_validate(
                obj=message,
                from_attributes=True,
            )
            for message in messages
        ]
    )


@router.get(path="/tutor/status")
def tutor_status(
    user: CurrentUser,
    settings: TutorSettingsDep,
) -> TutorStatusResponse:
    """Report whether the tutor is configured.

    Args:
        user: The signed-in user.
        settings: The tutor's settings.

    Returns:
        Whether it is on.
    """
    return TutorStatusResponse(enabled=settings.enabled)


@router.get(path="/exercises/{slug}/tutor/messages")
def list_messages(
    settings: EnabledTutorDep,
    exercise: ExerciseDep,
    user: CurrentUser,
    session: DbSession,
) -> TutorMessagesResponse:
    """Read the conversation about an exercise.

    Args:
        settings: The tutor's settings, which must be complete.
        exercise: The exercise.
        user: The signed-in user.
        session: Request-scoped database session.

    Returns:
        The messages, oldest first.

    Raises:
        HTTPException: 503 if ``LLM_API_KEY`` is empty, 404 for an unknown exercise.
    """
    return _response(
        messages=tutor.conversation(
            session=session,
            user_id=user.id,
            slug=exercise.meta.slug,
        )
    )


@router.post(path="/exercises/{slug}/tutor")
def ask_tutor(
    settings: EnabledTutorDep,
    exercise: ExerciseDep,
    body: TutorRequest,
    user: CurrentUser,
    engine: EngineDep,
) -> TutorMessagesResponse:
    """Ask the tutor for something, and save the question with the answer.

    Args:
        settings: The tutor's settings, which must be complete.
        exercise: The exercise.
        body: The action, the code and the chat message.
        user: The signed-in user.
        engine: Engine of the application database; no session is held while the
            provider works.

    Returns:
        The two new messages.

    Raises:
        HTTPException: 503 if ``LLM_API_KEY`` is empty, 404 for an unknown exercise,
            502 if the provider fails.
    """
    try:
        messages = tutor.ask(
            engine=engine,
            settings=settings,
            user_id=user.id,
            exercise=exercise,
            action=body.action,
            code=body.code,
            message=body.message,
        )
    except TutorFailedError as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(error),
        ) from error
    return _response(messages=messages)


@router.delete(
    path="/exercises/{slug}/tutor/messages",
    status_code=status.HTTP_204_NO_CONTENT,
)
def clear_messages(
    settings: EnabledTutorDep,
    exercise: ExerciseDep,
    user: CurrentUser,
    session: DbSession,
) -> Response:
    """Delete the conversation about an exercise. Safe to repeat.

    Args:
        settings: The tutor's settings, which must be complete.
        exercise: The exercise.
        user: The signed-in user.
        session: Request-scoped database session.

    Returns:
        An empty 204 response.

    Raises:
        HTTPException: 503 if ``LLM_API_KEY`` is empty, 404 for an unknown exercise.
    """
    tutor.clear(
        session=session,
        user_id=user.id,
        slug=exercise.meta.slug,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
