"""Email spelling and password rules for accounts."""

import pytest

from exceptions import InvalidPasswordError
from services import auth


def test_emails_are_trimmed_and_lowercased() -> None:
    assert auth.normalize_email(email="  Ada@Example.COM ") == "ada@example.com"


@pytest.mark.parametrize(
    argnames="length",
    argvalues=[
        8,
        128,
    ],
)
def test_passwords_of_8_to_128_characters_are_allowed(length: int) -> None:
    auth.check_password(password="x" * length)


@pytest.mark.parametrize(
    argnames="length",
    argvalues=[
        0,
        7,
        129,
    ],
)
def test_shorter_or_longer_passwords_are_refused(length: int) -> None:
    with pytest.raises(expected_exception=InvalidPasswordError):
        auth.check_password(password="x" * length)
