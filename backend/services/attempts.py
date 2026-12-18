"""Judge code, store drafts and attempts, and derive exercise status."""

import logging
from typing import Any

from sqlalchemy import Engine
from sqlalchemy.orm import Session

from exceptions import (
    AttemptNotFoundError,
    ExerciseNotFoundError,
    RunnerUnavailableError,
)
from repositories import (
    attempt as attempt_repository,
    draft as draft_repository,
)
from repositories.database import (
    current_time,
    session_scope,
)
from repositories.models import Attempt
from services.catalog import Catalog
from services.judge import (
    check_syntax,
    judge,
    syntax_error_outcome,
)
from services.models import (
    AttemptDetail,
    AttemptPage,
    AttemptSummary,
    Exercise,
    ExerciseStatus,
    JudgeOutcome,
    Kind,
    SyntaxErrorInfo,
)
from services.sandbox import (
    Sandbox,
    build_payload,
    wall_clock_seconds,
)

logger = logging.getLogger(__name__)

# PostgreSQL text and jsonb reject NUL, so it is stored as the replacement character.
NUL = "\0"
REPLACEMENT = "\ufffd"


def _clean(value: Any) -> Any:
    """Replace NUL characters in every string, dict key included.

    Args:
        value: A JSON-style value.

    Returns:
        A copy with no NUL character in any string.
    """
    if isinstance(value, str):
        return value.replace(NUL, REPLACEMENT)
    if isinstance(value, dict):
        return {_clean(key): _clean(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_clean(item) for item in value]
    return value


def _summary_fields(
    attempt: Attempt,
    exercise: Exercise,
) -> dict[str, Any]:
    """Collect the fields that both views of a stored attempt show.

    Args:
        attempt: The stored row.
        exercise: Its exercise.

    Returns:
        The fields of ``AttemptSummary``, for Pydantic to validate.
    """
    return {
        "id": attempt.id,
        "slug": attempt.exercise_slug,
        "title": exercise.meta.title,
        "difficulty": exercise.meta.difficulty,
        "kind": attempt.kind,
        "verdict": attempt.verdict,
        "passed_count": attempt.passed_count,
        "total_count": attempt.total_count,
        "duration_ms": attempt.duration_ms,
        "created_at": attempt.created_at,
    }


def _detail(
    attempt: Attempt,
    exercise: Exercise,
    syntax_error: SyntaxErrorInfo | None,
) -> AttemptDetail:
    """Build the full view of a stored attempt.

    Args:
        attempt: The stored row.
        exercise: Its exercise.
        syntax_error: Where the code failed to parse, if it did.

    Returns:
        The attempt with its code and results.
    """
    return AttemptDetail.model_validate(
        obj={
            **_summary_fields(
                attempt=attempt,
                exercise=exercise,
            ),
            "code": attempt.code,
            "sample_results": attempt.sample_results,
            "hidden_summary": attempt.hidden_summary,
            "syntax_error": syntax_error,
        }
    )


def _outcome(
    sandbox: Sandbox,
    exercise: Exercise,
    kind: Kind,
    code: str,
) -> JudgeOutcome:
    """Check and judge code, holding no database connection.

    Args:
        sandbox: Where the code runs.
        exercise: The exercise.
        kind: ``run`` or ``submit``.
        code: The user's code, as typed.

    Returns:
        The judge's outcome.

    Raises:
        RunnerUnavailableError: If the runner fails.
    """
    error = check_syntax(code=code)
    if error is not None:
        return syntax_error_outcome(
            exercise=exercise,
            kind=kind,
            error=error,
        )
    output = sandbox.run(
        payload=build_payload(
            exercise=exercise,
            kind=kind,
            code=code,
        ),
        wall_clock=wall_clock_seconds(
            exercise=exercise,
            kind=kind,
        ),
    )
    return judge(
        exercise=exercise,
        kind=kind,
        output=output,
    )


def judge_and_record(
    engine: Engine,
    sandbox: Sandbox,
    user_id: int,
    exercise: Exercise,
    kind: Kind,
    code: str,
) -> AttemptDetail:
    """Judge code, then save the draft and the attempt in one transaction.

    No database session is open while the sandbox runs. A draft saved after this
    request arrived is newer than its code, so it is kept.

    Args:
        engine: Engine of the application database.
        sandbox: Where the code runs.
        user_id: The signed-in user.
        exercise: The exercise.
        kind: ``run`` or ``submit``.
        code: The user's code.

    Returns:
        The saved attempt, with its results.

    Raises:
        RunnerUnavailableError: If the runner is unavailable or fails; nothing is
            saved.
    """
    status = sandbox.status()
    if not status.available:
        raise RunnerUnavailableError(
            reason=status.reason or "the runner is unavailable"
        )
    with session_scope(engine=engine) as session:
        received_at = current_time(session=session)
    outcome = _outcome(
        sandbox=sandbox,
        exercise=exercise,
        kind=kind,
        code=code,
    )
    stored_code = _clean(code)
    with session_scope(engine=engine) as session:
        draft_repository.upsert_draft(
            session=session,
            user_id=user_id,
            exercise_slug=exercise.meta.slug,
            code=stored_code,
            received_at=received_at,
        )
        attempt = attempt_repository.create_attempt(
            session=session,
            user_id=user_id,
            exercise_slug=exercise.meta.slug,
            kind=kind,
            code=stored_code,
            verdict=outcome.verdict,
            passed_count=outcome.passed_count,
            total_count=outcome.total_count,
            sample_results=_clean(
                [item.model_dump(mode="json") for item in outcome.sample_results]
            ),
            hidden_summary=(
                None
                if outcome.hidden_summary is None
                else outcome.hidden_summary.model_dump(mode="json")
            ),
            duration_ms=outcome.duration_ms,
        )
        return _detail(
            attempt=attempt,
            exercise=exercise,
            syntax_error=outcome.syntax_error,
        )


def save_draft(
    session: Session,
    user_id: int,
    slug: str,
    code: str,
) -> None:
    """Save the editor contents.

    Args:
        session: Session whose transaction the write joins.
        user_id: The signed-in user.
        slug: The exercise's slug.
        code: The code to keep.
    """
    draft_repository.upsert_draft(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
        code=_clean(code),
    )


def get_draft(
    session: Session,
    user_id: int,
    slug: str,
) -> str | None:
    """Read the user's draft.

    Args:
        session: Session to query with.
        user_id: The signed-in user.
        slug: The exercise's slug.

    Returns:
        The saved code, or None if there is no draft.
    """
    return draft_repository.get_draft(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
    )


def statuses(
    session: Session,
    user_id: int,
) -> dict[str, ExerciseStatus]:
    """Derive the status of every exercise the user has tried.

    Args:
        session: Session to query with.
        user_id: The signed-in user.

    Returns:
        Slug to ``solved`` (an accepted submit) or ``attempted``. Slugs with no
        attempt are absent; callers treat them as ``not_started``.
    """
    return {
        slug: "solved" if solved else "attempted"
        for slug, solved in attempt_repository.slug_progress(
            session=session,
            user_id=user_id,
        ).items()
    }


def list_attempts(
    session: Session,
    catalog: Catalog,
    user_id: int,
    slug: str | None,
    before: int | None,
    limit: int,
) -> AttemptPage:
    """List the user's attempts, newest first.

    Args:
        session: Session to query with.
        catalog: The loaded exercises.
        user_id: The signed-in user.
        slug: Only this exercise's attempts, or None for all.
        before: Only attempts with a smaller id, or None for the newest.
        limit: The page size.

    Returns:
        The page. Attempts whose exercise has been removed are skipped, and an
        unknown slug gives an empty page.
    """
    if slug is not None:
        try:
            catalog.get(slug=slug)
        except ExerciseNotFoundError:
            return AttemptPage(
                items=[],
                next_before=None,
            )
    rows = attempt_repository.list_attempts(
        session=session,
        user_id=user_id,
        exercise_slug=slug,
        before=before,
        limit=limit,
    )
    items: list[AttemptSummary] = []
    for row in rows:
        try:
            exercise = catalog.get(slug=row.exercise_slug)
        except ExerciseNotFoundError:
            logger.warning(
                "Skipping attempt %s: exercise %s was removed",
                row.id,
                row.exercise_slug,
            )
            continue
        items.append(
            AttemptSummary.model_validate(
                obj=_summary_fields(
                    attempt=row,
                    exercise=exercise,
                )
            )
        )
    return AttemptPage(
        items=items,
        next_before=rows[-1].id if len(rows) == limit else None,
    )


def get_attempt(
    session: Session,
    catalog: Catalog,
    user_id: int,
    attempt_id: int,
) -> AttemptDetail:
    """Read one of the user's attempts.

    Args:
        session: Session to query with.
        catalog: The loaded exercises.
        user_id: The signed-in user.
        attempt_id: The attempt's id.

    Returns:
        The attempt, with ``syntax_error`` recomputed for a syntax-error verdict.

    Raises:
        AttemptNotFoundError: If it is missing, someone else's, or its exercise
            was removed.
    """
    row = attempt_repository.get_attempt(
        session=session,
        user_id=user_id,
        attempt_id=attempt_id,
    )
    if row is None:
        raise AttemptNotFoundError(attempt_id)
    try:
        exercise = catalog.get(slug=row.exercise_slug)
    except ExerciseNotFoundError:
        raise AttemptNotFoundError(attempt_id) from None
    return _detail(
        attempt=row,
        exercise=exercise,
        syntax_error=(
            check_syntax(code=row.code) if row.verdict == "syntax_error" else None
        ),
    )
