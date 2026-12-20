"""Read and end the signed-in user's open timed test."""

from fastapi import (
    APIRouter,
    Response,
    status,
)

from api.dependencies import (
    CatalogDep,
    CurrentUser,
    DbSession,
)
from api.schemas import (
    CurrentTimedRunResponse,
    TimedRunResponse,
)
from services import timed_run

router = APIRouter(prefix="/timed-run")


@router.get(path="")
def get_timed_run(
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
) -> CurrentTimedRunResponse:
    """Read the open test, so a reload or another page can show it.

    Args:
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.

    Returns:
        The test, or null if none is open.
    """
    run = timed_run.get_open(
        session=session,
        catalog=catalog,
        user_id=user.id,
    )
    return CurrentTimedRunResponse(
        timed_run=(
            None
            if run is None
            else TimedRunResponse.model_validate(
                obj=run,
                from_attributes=True,
            )
        )
    )


@router.post(
    path="/end",
    status_code=status.HTTP_204_NO_CONTENT,
)
def end_timed_run(
    user: CurrentUser,
    session: DbSession,
) -> Response:
    """End the open test as not finished. Safe to repeat.

    Args:
        user: The signed-in user.
        session: Request-scoped database session.

    Returns:
        An empty 204 response.
    """
    timed_run.end(
        session=session,
        user_id=user.id,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
