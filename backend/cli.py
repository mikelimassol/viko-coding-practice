"""Run admin commands: ``python -m cli reset-password <email>``."""

import argparse
import sys
from collections.abc import (
    Callable,
    Sequence,
)
from getpass import getpass
from os import environ

from exceptions import (
    InvalidPasswordError,
    UserNotFoundError,
)
from repositories.database import (
    create_db_engine,
    session_scope,
)
from services import auth


def main(
    argv: Sequence[str] | None = None,
    prompt: Callable[[str], str] = getpass,
    database_url: str | None = None,
) -> int:
    """Run a command from the command line.

    Args:
        argv: The arguments after the program name. Defaults to ``sys.argv[1:]``.
        prompt: Asks for a password without echoing it; tests pass a fake.
        database_url: SQLAlchemy URL of the application database. Defaults to the
            ``DATABASE_URL`` environment variable.

    Returns:
        The exit status: 0 on success, 1 on an error the user can fix.

    Raises:
        KeyError: If no database URL is given and ``DATABASE_URL`` is not set.
    """
    parser = argparse.ArgumentParser(prog="python -m cli")
    commands = parser.add_subparsers(
        dest="command",
        required=True,
    )
    reset = commands.add_parser(
        name="reset-password",
        help="Set a new password for an account and sign it out everywhere.",
    )
    reset.add_argument("email")
    arguments = parser.parse_args(args=argv)

    password = prompt("New password: ")
    if prompt("Repeat the new password: ") != password:
        print(
            "The passwords do not match.",
            file=sys.stderr,
        )
        return 1
    engine = create_db_engine(database_url=database_url or environ["DATABASE_URL"])
    try:
        with session_scope(engine=engine) as session:
            auth.reset_password(
                session=session,
                email=arguments.email,
                password=password,
            )
    except InvalidPasswordError as error:
        print(
            f"The password is not allowed. {error}",
            file=sys.stderr,
        )
        return 1
    except UserNotFoundError:
        print(
            f"No account has the email {arguments.email}.",
            file=sys.stderr,
        )
        return 1
    finally:
        engine.dispose()
    print(f"Password reset for {arguments.email}. All its sessions were signed out.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
