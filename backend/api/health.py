"""Report whether the API and its database are up."""

from fastapi import (
    APIRouter,
    HTTPException,
    status,
)

from api.dependencies import DbSession
from api.schemas import HealthResponse
from exceptions import DatabaseUnavailableError
from repositories.database import ping

router = APIRouter()


@router.get(path="/health")
def health(session: DbSession) -> HealthResponse:
    """Report that the API is responding and can reach its database.

    Args:
        session: Database session to check.

    Returns:
        A response whose status is always "ok".

    Raises:
        HTTPException: 503 if the database does not answer.
    """
    try:
        ping(session=session)
    except DatabaseUnavailableError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="The database is unavailable.",
        ) from error
    return HealthResponse(status="ok")
