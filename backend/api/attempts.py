"""List and read the signed-in user's attempts."""

from typing import Annotated

from fastapi import (
    APIRouter,
    HTTPException,
    Path,
    Query,
    status,
)

from api.dependencies import (
    CatalogDep,
    CurrentUser,
    DbSession,
)
from api.schemas import (
    AttemptDetailResponse,
    AttemptListResponse,
)
from exceptions import AttemptNotFoundError
from services import attempts
from services.models import (
    Kind,
    Verdict,
)

router = APIRouter(prefix="/attempts")

# The largest value of the integer id column.
MAX_ID = 2**31 - 1


@router.get(path="")
def list_attempts(
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
    slug: str | None = None,
    verdict: Verdict | None = None,
    kind: Kind | None = None,
    before: Annotated[
        int | None,
        Query(
            ge=1,
            le=MAX_ID,
        ),
    ] = None,
    limit: Annotated[
        int,
        Query(
            ge=1,
            le=50,
        ),
    ] = 20,
) -> AttemptListResponse:
    """List the user's attempts, newest first.

    Args:
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.
        slug: Only this exercise's attempts; an unknown slug has none.
        verdict: Only attempts with this verdict.
        kind: Only runs or only submits.
        before: Only attempts with a smaller id, for the next page.
        limit: The page size, 1 to 50.

    Returns:
        The page.
    """
    return AttemptListResponse.model_validate(
        obj=attempts.list_attempts(
            session=session,
            catalog=catalog,
            user_id=user.id,
            slug=slug,
            verdict=verdict,
            kind=kind,
            before=before,
            limit=limit,
        ),
        from_attributes=True,
    )


@router.get(path="/{attemptId}")
def get_attempt(
    attempt_id: Annotated[
        int,
        Path(
            alias="attemptId",
            ge=1,
            le=MAX_ID,
        ),
    ],
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
) -> AttemptDetailResponse:
    """Read one of the user's attempts.

    Args:
        attempt_id: The attempt's id.
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.

    Returns:
        The attempt with its code and results.

    Raises:
        HTTPException: 404 if it is missing, someone else's, or its exercise was
            removed.
    """
    try:
        detail = attempts.get_attempt(
            session=session,
            catalog=catalog,
            user_id=user.id,
            attempt_id=attempt_id,
        )
    except AttemptNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No such attempt.",
        ) from error
    return AttemptDetailResponse.model_validate(
        obj=detail,
        from_attributes=True,
    )
