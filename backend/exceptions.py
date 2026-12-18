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
