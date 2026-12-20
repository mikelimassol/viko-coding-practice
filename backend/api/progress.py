"""Summarise the signed-in user's progress."""

from zoneinfo import ZoneInfo

from fastapi import APIRouter

from api.dependencies import (
    CatalogDep,
    CurrentUser,
    DbSession,
)
from api.schemas import ProgressResponse
from services import progress

router = APIRouter(prefix="/progress")


@router.get(path="")
def get_progress(
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
    tz: ZoneInfo,
) -> ProgressResponse:
    """Summarise what the user has solved.

    Args:
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.
        tz: The browser's IANA time zone, which decides when a day starts. An
            unknown zone is a 422.

    Returns:
        The summary.
    """
    return ProgressResponse.model_validate(
        obj=progress.get_progress(
            session=session,
            catalog=catalog,
            user_id=user.id,
            time_zone=tz,
        ),
        from_attributes=True,
    )
