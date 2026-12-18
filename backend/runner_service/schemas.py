"""What the app and the runner service send each other."""

from typing import (
    Annotated,
    Any,
)

from pydantic import (
    ConfigDict,
    Field,
)

from services.models import CamelModel
from services.sandbox import WALL_CLOCK_CAP_SECONDS


class RunRequest(CamelModel):
    """One payload to run.

    Attributes:
        payload: What the runner reads on stdin.
        wall_clock: Seconds the container may run.
    """

    model_config = ConfigDict(extra="forbid")

    payload: dict[str, Any]
    wall_clock: Annotated[
        float,
        Field(
            gt=0,
            le=WALL_CLOCK_CAP_SECONDS,
        ),
    ]


class RunFailure(CamelModel):
    """Why a payload could not be run; sent with a 503.

    Attributes:
        reason: Why the runner is unavailable, or None when it is only busy.
    """

    reason: str | None
