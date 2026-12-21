"""Errors shared across packages: raised in one, caught in another."""


class DatabaseUnavailableError(Exception):
    """The database cannot be reached or does not answer."""


class EmailTakenError(Exception):
    """Someone has already signed up with this email."""


class InvalidCredentialsError(Exception):
    """The email and password do not match an account."""


class InvalidPasswordError(Exception):
    """A new password is too short or too long."""


class SignUpClosedError(Exception):
    """An account exists and ALLOW_SIGNUP is not set, so no one else may sign up."""


class UserNotFoundError(Exception):
    """No account has this email."""


class RateLimitedError(Exception):
    """Too many requests in the current window.

    Attributes:
        retry_after: Whole seconds until the next request would be allowed.
    """

    def __init__(self, retry_after: int) -> None:
        """Say how long to wait.

        Args:
            retry_after: Whole seconds until the next request would be allowed.
        """
        super().__init__(f"Rate limited; retry after {retry_after}s")
        self.retry_after = retry_after


class CatalogError(Exception):
    """An exercise folder is missing a file or fails validation."""


class ExerciseNotFoundError(Exception):
    """No exercise has this slug."""


class RunnerUnavailableError(Exception):
    """The code runner can't run code: Docker is down or the image is missing.

    The message is the setup advice the user sees (PLAN.md §5).

    Attributes:
        reason: Why, in words that fit "Code runner unavailable: <reason>."
    """

    def __init__(self, reason: str) -> None:
        """Say why the runner is unavailable.

        Args:
            reason: Why, in words that fit "Code runner unavailable: <reason>."
        """
        super().__init__(
            f"Code runner unavailable: {reason}. "
            "Start Docker and run scripts/start-mac.sh (it builds the runner image)."
        )
        self.reason = reason


class RunnerBusyError(Exception):
    """Every sandbox stayed in use for as long as a run may wait."""

    def __init__(self) -> None:
        """Say what the user sees."""
        super().__init__("Code runner busy. Wait a moment and try again.")


class AttemptNotFoundError(Exception):
    """No attempt with this id belongs to the user, or its exercise was removed."""


class TimedRunOpenError(Exception):
    """The user already has an open timed test."""


class TutorFailedError(Exception):
    """The LLM provider failed or gave no answer. The message is what the user sees."""

    def __init__(self, reason: str) -> None:
        """Say what went wrong.

        Args:
            reason: Why, in words that fit "The AI tutor failed: <reason>."
        """
        super().__init__(f"The AI tutor failed: {reason}. Try again.")
