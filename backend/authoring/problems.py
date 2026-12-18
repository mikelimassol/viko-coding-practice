"""Put a validation error into words for the author."""

from pydantic import ValidationError


def first_problem(error: ValidationError) -> str:
    """Describe a validation error's first problem.

    Args:
        error: The error.

    Returns:
        The field, if the problem is in one, and the reason.
    """
    first = error.errors()[0]
    return ": ".join(
        part for part in (".".join(map(str, first["loc"])), first["msg"]) if part
    )
