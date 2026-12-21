"""The essentials course, with the signed-in user's progress."""

from fastapi import APIRouter

from api.dependencies import (
    CatalogDep,
    CourseDep,
    CurrentUser,
    DbSession,
)
from api.schemas import CourseResponse
from services import (
    attempts,
    course as course_service,
)

router = APIRouter(prefix="/course")


@router.get(path="")
def get_course(
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
    course: CourseDep,
) -> CourseResponse:
    """Show the course: its chapters, lessons and the user's progress.

    Args:
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.
        course: The course.

    Returns:
        The chapters with each exercise's status, and the next exercise to do.
    """
    view = course_service.course_progress(
        course=course,
        catalog=catalog,
        statuses=attempts.statuses(
            session=session,
            user_id=user.id,
        ),
    )
    return CourseResponse.model_validate(
        obj=view,
        from_attributes=True,
    )
