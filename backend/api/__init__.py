"""Register the /api routes."""

from collections.abc import Iterable

from fastapi import (
    APIRouter,
    Depends,
)

from api import (
    attempts,
    auth,
    course,
    exercises,
    health,
    progress,
    runner,
    timed_run,
    tutor,
)
from api.dependencies import get_current_user


def build_router(
    public: Iterable[APIRouter],
    protected: Iterable[APIRouter],
) -> APIRouter:
    """Assemble the feature routers under /api.

    Every route of a protected feature requires a signed-in user, so a new route
    cannot be left open by forgetting ``CurrentUser``.

    Args:
        public: Feature routers anyone may call.
        protected: Feature routers that need a signed-in user.

    Returns:
        The /api router.
    """
    router = APIRouter(prefix="/api")
    for feature in public:
        router.include_router(router=feature)
    for feature in protected:
        router.include_router(
            router=feature,
            dependencies=[Depends(dependency=get_current_user)],
        )
    return router


router = build_router(
    public=(
        health.router,
        auth.router,
    ),
    protected=(
        exercises.router,
        attempts.router,
        course.router,
        progress.router,
        runner.router,
        timed_run.router,
        tutor.router,
    ),
)
