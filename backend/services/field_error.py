"""Put a validation error of an exercise file into words."""

from pydantic import ValidationError


def field_error(error: ValidationError) -> str:
    """Name the field of a validation error's first problem.

    Args:
        error: The error.

    Returns:
        The dotted location and the reason, or only the reason when the problem is
        the whole document.
    """
    first = error.errors()[0]
    place = ".".join(str(part) for part in first["loc"])
    return f"{place}: {first['msg']}" if place else first["msg"]
