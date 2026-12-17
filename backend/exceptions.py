"""Errors shared across packages: raised in one, caught in another."""


class DatabaseUnavailableError(Exception):
    """The database cannot be reached or does not answer."""
