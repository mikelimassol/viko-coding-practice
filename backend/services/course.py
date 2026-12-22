"""The essentials course: chapters of exercises by pattern, each with a lesson."""

from collections import Counter
from collections.abc import Mapping
from pathlib import Path

from pydantic import ValidationError

from exceptions import (
    CatalogError,
    ExerciseNotFoundError,
)
from services.catalog import (
    Catalog,
)
from services.field_error import field_error
from services.models import (
    Course,
    CourseChapter,
    CourseChapterView,
    CourseExerciseView,
    CourseFile,
    CourseView,
    Difficulty,
    ExerciseStatus,
)
from services.sections import read_sections

FILE_NAME = "course.json"
LESSONS_DIR = "_lessons"
# Every lesson has these sections, in this order.
LESSON_SECTIONS = [
    "When to use it",
    "How to spot it",
    "Template",
    "Common mistakes",
]
_DIFFICULTY_ORDER: dict[Difficulty, int] = {
    "easy": 0,
    "medium": 1,
    "hard": 2,
}


def load_course(
    root: Path,
    catalog: Catalog,
) -> Course:
    """Read and check ``course.json`` and the lessons of its chapters.

    Args:
        root: The exercises directory.
        catalog: Every exercise there is.

    Returns:
        The course, or one with no chapters if there is no such file.

    Raises:
        CatalogError: If the file or a lesson is invalid, a pattern has two chapters,
            or an exercise is unknown, listed twice, in the wrong chapter or out of
            difficulty order.
    """
    path = root / FILE_NAME
    if not path.exists():
        return Course(chapters=[])
    try:
        course = CourseFile.model_validate_json(json_data=path.read_bytes())
    except OSError as error:
        raise CatalogError(f"{path}: cannot read: {error}") from error
    except ValidationError as error:
        raise CatalogError(f"{path}: {field_error(error=error)}") from error
    _check_lists(
        path=path,
        course=course,
        catalog=catalog,
    )
    return Course(
        chapters=[
            CourseChapter(
                pattern=chapter.pattern,
                title=chapter.title,
                lesson=read_sections(
                    path=root / LESSONS_DIR / f"{chapter.pattern}.md",
                    sections=LESSON_SECTIONS,
                ),
                slugs=chapter.exercises,
            )
            for chapter in course.chapters
        ]
    )


def _check_lists(
    path: Path,
    course: CourseFile,
    catalog: Catalog,
) -> None:
    """Check the chapters and their exercises against the catalog.

    Args:
        path: The course file, for the error messages.
        course: Its contents.
        catalog: Every exercise there is.

    Raises:
        CatalogError: If a pattern has two chapters, or an exercise is unknown,
            listed twice, in the wrong chapter or out of difficulty order.
    """
    patterns = Counter(chapter.pattern for chapter in course.chapters)
    repeated = sorted(pattern for pattern, count in patterns.items() if count > 1)
    if repeated:
        raise CatalogError(f"{path}: more than one chapter for: {', '.join(repeated)}")
    slugs = Counter(slug for chapter in course.chapters for slug in chapter.exercises)
    twice = sorted(slug for slug, count in slugs.items() if count > 1)
    if twice:
        raise CatalogError(f"{path}: listed more than once: {', '.join(twice)}")
    for chapter in course.chapters:
        previous = 0
        for slug in chapter.exercises:
            try:
                meta = catalog.get(slug=slug).meta
            except ExerciseNotFoundError:
                raise CatalogError(f"{path}: no such exercise: {slug}") from None
            if meta.pattern != chapter.pattern:
                raise CatalogError(
                    f"{path}: {slug} is a {meta.pattern} exercise, "
                    f"not {chapter.pattern}"
                )
            level = _DIFFICULTY_ORDER[meta.difficulty]
            if level < previous:
                raise CatalogError(
                    f"{path}: {slug} is easier than the exercise before it "
                    f"in {chapter.pattern}"
                )
            previous = level


def course_progress(
    course: Course,
    catalog: Catalog,
    statuses: Mapping[str, ExerciseStatus],
) -> CourseView:
    """Show the course with the user's progress.

    Args:
        course: The course.
        catalog: The exercises.
        statuses: The user's status per tried exercise.

    Returns:
        The chapters with each exercise's status, the solved counts, and the first
        exercise not yet solved.
    """
    chapters = []
    for chapter in course.chapters:
        exercises = []
        for slug in chapter.slugs:
            meta = catalog.get(slug=slug).meta
            exercises.append(
                CourseExerciseView(
                    slug=slug,
                    title=meta.title,
                    difficulty=meta.difficulty,
                    status=statuses.get(slug, "not_started"),
                )
            )
        chapters.append(
            CourseChapterView(
                pattern=chapter.pattern,
                title=chapter.title,
                lesson=chapter.lesson,
                exercises=exercises,
                solved=sum(item.status == "solved" for item in exercises),
            )
        )
    unsolved = (
        item
        for chapter_view in chapters
        for item in chapter_view.exercises
        if item.status != "solved"
    )
    return CourseView(
        chapters=chapters,
        next=next(unsolved, None),
    )
