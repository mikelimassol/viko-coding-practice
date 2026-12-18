"""Models that services take and return, and the camelCase base they share."""

from pydantic import (
    BaseModel,
    ConfigDict,
)
from pydantic.alias_generators import to_camel


class CamelModel(BaseModel):
    """A model whose JSON uses camelCase names for its snake_case attributes.

    The API and exercise.json use camelCase; subclasses accept either spelling and
    always write camelCase.
    """

    model_config = ConfigDict(
        alias_generator=to_camel,
        validate_by_name=True,
        validate_by_alias=True,
        serialize_by_alias=True,
    )


class Account(BaseModel):
    """A signed-in user, as services hand them to the API.

    Attributes:
        id: The user's id.
        email: Sign-in address, in lowercase.
    """

    model_config = ConfigDict(frozen=True)

    id: int
    email: str


class SignedIn(BaseModel):
    """The result of signing up or in: the account and its new session token.

    Attributes:
        account: The signed-in user.
        token: The session token for the cookie. Only its hash is stored.
    """

    account: Account
    token: str
