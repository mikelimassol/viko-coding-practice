"""List and open exercises, save drafts, and Run or Submit code."""

from fastapi import (
    APIRouter,
    HTTPException,
    Response,
    status,
)
from sqlalchemy import Engine

from api.dependencies import (
    CatalogDep,
    CurrentUser,
    DbSession,
    EngineDep,
    SandboxDep,
)
from api.schemas import (
    AttemptDetailResponse,
    CodeRequest,
    ExerciseDetailResponse,
    ExerciseListResponse,
    ExerciseSummaryResponse,
    SolutionResponse,
    TimedRunRequest,
    TimedRunResponse,
)
from exceptions import (
    ExerciseNotFoundError,
    RunnerBusyError,
    RunnerUnavailableError,
    TimedRunOpenError,
)
from services import (
    attempts,
    draft,
    timed_run,
)
from services.catalog import Catalog
from services.models import (
    Account,
    Difficulty,
    Exercise,
    Kind,
    Pattern,
)
from services.sandbox import Sandbox

router = APIRouter(prefix="/exercises")


def _find(
    catalog: Catalog,
    slug: str,
) -> Exercise:
    """Find an exercise or answer 404.

    Args:
        catalog: The loaded exercises.
        slug: The exercise's slug.

    Returns:
        The exercise.

    Raises:
        HTTPException: 404 if there is no such exercise.
    """
    try:
        return catalog.get(slug=slug)
    except ExerciseNotFoundError as error:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No such exercise.",
        ) from error


@router.get(path="")
def list_exercises(
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
    difficulty: Difficulty | None = None,
    topic: str | None = None,
    pattern: Pattern | None = None,
    q: str | None = None,
) -> ExerciseListResponse:
    """List the exercises that match the filters, with the user's status and best time.

    Args:
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.
        difficulty: Required difficulty.
        topic: A topic the exercise must have.
        pattern: Required pattern.
        q: Case-insensitive part of the title.

    Returns:
        The matching exercises in library order.
    """
    user_statuses = attempts.statuses(
        session=session,
        user_id=user.id,
    )
    best_times = timed_run.best_times(
        session=session,
        user_id=user.id,
    )
    return ExerciseListResponse(
        items=[
            ExerciseSummaryResponse(
                slug=exercise.meta.slug,
                title=exercise.meta.title,
                difficulty=exercise.meta.difficulty,
                topics=exercise.meta.topics,
                pattern=exercise.meta.pattern,
                favourite=exercise.favourite,
                status=user_statuses.get(exercise.meta.slug, "not_started"),
                best_time_seconds=best_times.get(exercise.meta.slug),
            )
            for exercise in catalog.search(
                difficulty=difficulty,
                topic=topic,
                pattern=pattern,
                q=q,
            )
        ]
    )


@router.get(path="/{slug}")
def get_exercise(
    slug: str,
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
) -> ExerciseDetailResponse:
    """Open an exercise with the user's draft, status and best time.

    Args:
        slug: The exercise's slug.
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.

    Returns:
        The exercise, its sample cases and the draft; never the hidden cases or
        the solution.

    Raises:
        HTTPException: 404 if there is no such exercise.
    """
    exercise = _find(
        catalog=catalog,
        slug=slug,
    )
    meta = exercise.meta
    return ExerciseDetailResponse(
        slug=meta.slug,
        title=meta.title,
        difficulty=meta.difficulty,
        topics=meta.topics,
        pattern=meta.pattern,
        favourite=exercise.favourite,
        status=attempts.statuses(
            session=session,
            user_id=user.id,
        ).get(slug, "not_started"),
        best_time_seconds=timed_run.best_times(
            session=session,
            user_id=user.id,
        ).get(slug),
        prompt=exercise.prompt,
        examples=meta.examples,
        constraints=meta.constraints,
        entrypoint=meta.entrypoint,
        starter=exercise.starter,
        samples=exercise.samples,
        draft=draft.get_draft(
            session=session,
            user_id=user.id,
            slug=slug,
        ),
        source=meta.source,
        time_limit_ms=meta.time_limit_ms,
    )


@router.put(
    path="/{slug}/draft",
    status_code=status.HTTP_204_NO_CONTENT,
)
def save_draft(
    slug: str,
    body: CodeRequest,
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
) -> Response:
    """Save the editor contents.

    Args:
        slug: The exercise's slug.
        body: The code.
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.

    Returns:
        An empty 204 response.

    Raises:
        HTTPException: 404 if there is no such exercise.
    """
    _find(
        catalog=catalog,
        slug=slug,
    )
    draft.save_draft(
        session=session,
        user_id=user.id,
        slug=slug,
        code=body.code,
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get(path="/{slug}/solution")
def get_solution(
    slug: str,
    catalog: CatalogDep,
) -> SolutionResponse:
    """Show the reference solution.

    Args:
        slug: The exercise's slug.
        catalog: The loaded exercises.

    Returns:
        The contents of ``solution.py`` and ``explanation.md``.

    Raises:
        HTTPException: 404 if there is no such exercise.
    """
    exercise = _find(
        catalog=catalog,
        slug=slug,
    )
    return SolutionResponse(
        code=exercise.solution,
        explanation=exercise.explanation,
    )


@router.post(
    path="/{slug}/timed-run",
    status_code=status.HTTP_201_CREATED,
)
def start_timed_run(
    slug: str,
    body: TimedRunRequest,
    user: CurrentUser,
    session: DbSession,
    catalog: CatalogDep,
) -> TimedRunResponse:
    """Start a timed test of the exercise.

    Args:
        slug: The exercise's slug.
        body: The time limit.
        user: The signed-in user.
        session: Request-scoped database session.
        catalog: The loaded exercises.

    Returns:
        The new test.

    Raises:
        HTTPException: 404 if there is no such exercise, 409 if another timed test is
            open.
    """
    exercise = _find(
        catalog=catalog,
        slug=slug,
    )
    try:
        run = timed_run.start(
            session=session,
            catalog=catalog,
            user_id=user.id,
            exercise=exercise,
            time_limit_seconds=body.time_limit_seconds,
        )
    except TimedRunOpenError as error:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Another timed test is still running. End it first.",
        ) from error
    return TimedRunResponse.model_validate(
        obj=run,
        from_attributes=True,
    )


def _judge(
    kind: Kind,
    slug: str,
    body: CodeRequest,
    user: Account,
    engine: Engine,
    sandbox: Sandbox,
    catalog: Catalog,
) -> AttemptDetailResponse:
    """Judge code and save the attempt, or answer 404 or 503.

    Args:
        kind: ``run`` or ``submit``.
        slug: The exercise's slug.
        body: The code.
        user: The signed-in user.
        engine: Engine of the application database.
        sandbox: The code runner.
        catalog: The loaded exercises.

    Returns:
        The saved attempt with its results.

    Raises:
        HTTPException: 404 if there is no such exercise, 503 if the runner is
            unavailable or busy.
    """
    exercise = _find(
        catalog=catalog,
        slug=slug,
    )
    try:
        detail = attempts.judge_and_record(
            engine=engine,
            sandbox=sandbox,
            user_id=user.id,
            exercise=exercise,
            kind=kind,
            code=body.code,
        )
    except (RunnerBusyError, RunnerUnavailableError) as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error
    return AttemptDetailResponse.model_validate(
        obj=detail,
        from_attributes=True,
    )


@router.post(path="/{slug}/run")
def run(
    slug: str,
    body: CodeRequest,
    user: CurrentUser,
    engine: EngineDep,
    sandbox: SandboxDep,
    catalog: CatalogDep,
) -> AttemptDetailResponse:
    """Check the code against the sample cases.

    Args:
        slug: The exercise's slug.
        body: The code.
        user: The signed-in user.
        engine: Engine of the application database; no session is held while the
            code runs.
        sandbox: The code runner.
        catalog: The loaded exercises.

    Returns:
        The saved attempt with its results.

    Raises:
        HTTPException: 404 if there is no such exercise, 503 if the runner is
            unavailable or busy.
    """
    return _judge(
        kind="run",
        slug=slug,
        body=body,
        user=user,
        engine=engine,
        sandbox=sandbox,
        catalog=catalog,
    )


@router.post(path="/{slug}/submit")
def submit(
    slug: str,
    body: CodeRequest,
    user: CurrentUser,
    engine: EngineDep,
    sandbox: SandboxDep,
    catalog: CatalogDep,
) -> AttemptDetailResponse:
    """Check the code against the sample and hidden cases.

    Args:
        slug: The exercise's slug.
        body: The code.
        user: The signed-in user.
        engine: Engine of the application database; no session is held while the
            code runs.
        sandbox: The code runner.
        catalog: The loaded exercises.

    Returns:
        The saved attempt with its results and the hidden summary.

    Raises:
        HTTPException: 404 if there is no such exercise, 503 if the runner is
            unavailable or busy.
    """
    return _judge(
        kind="submit",
        slug=slug,
        body=body,
        user=user,
        engine=engine,
        sandbox=sandbox,
        catalog=catalog,
    )
