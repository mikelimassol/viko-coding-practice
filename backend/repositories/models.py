"""SQLAlchemy mapped models and the declarative base shared with Alembic."""

from datetime import datetime
from typing import Any

from sqlalchemy import (
    JSON,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Index,
    MetaData,
    String,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
)

# Stable constraint names so Alembic autogenerate can detect and rename them.
NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base whose metadata names every constraint."""

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class User(Base):
    """A person who can sign in.

    Attributes:
        id: Surrogate primary key.
        email: Unique sign-in address, stored trimmed and lowercase.
        password_hash: Argon2 hash of the password.
        created_at: When the row was inserted, set by the database.
    """

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(
        Identity(),
        primary_key=True,
    )
    email: Mapped[str] = mapped_column(
        String(length=320),
        unique=True,
    )
    password_hash: Mapped[str] = mapped_column(String(length=255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class UserSession(Base):
    """A signed-in browser, identified by the hash of its session cookie.

    Named UserSession so it does not clash with SQLAlchemy's Session.

    Attributes:
        id: Surrogate primary key.
        user_id: The signed-in user; the session goes when the user does.
        token_hash: SHA-256 hex digest of the cookie token. The token itself is never
            stored, so a database leak does not leak live sessions.
        expires_at: When the session stops being accepted.
        created_at: When the user signed in, set by the database.
    """

    __tablename__ = "sessions"

    id: Mapped[int] = mapped_column(
        Identity(),
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            column="users.id",
            ondelete="CASCADE",
        ),
        index=True,
    )
    token_hash: Mapped[str] = mapped_column(
        String(length=64),
        unique=True,
    )
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class Draft(Base):
    """The latest editor contents for one user and exercise.

    Attributes:
        user_id: The owner; their drafts go when they do.
        exercise_slug: Folder name under exercises/. Not a foreign key, because
            exercises are files.
        code: The code in the editor.
        updated_at: When the draft last changed.
    """

    __tablename__ = "drafts"

    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            column="users.id",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )
    exercise_slug: Mapped[str] = mapped_column(
        String(length=100),
        primary_key=True,
    )
    code: Mapped[str] = mapped_column(Text)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )


class Attempt(Base):
    """One judged Run or Submit. Rows are never updated or deleted.

    Attributes:
        id: Surrogate primary key, also the order attempts were made in.
        user_id: The owner; their attempts go when they do.
        exercise_slug: Folder name under exercises/.
        kind: "run" or "submit".
        code: The exact code that was judged.
        verdict: The judge's overall result.
        passed_count: Cases that passed.
        total_count: Cases sent to the runner, including any not run.
        sample_results: Per-case sample details, as shown to the user.
        hidden_summary: Counts for the hidden cases, or None for a run. Never holds
            hidden inputs or outputs.
        duration_ms: How long the cases ran for.
        created_at: When the row was inserted, set by the database.
    """

    __tablename__ = "attempts"
    __table_args__ = (
        CheckConstraint(
            sqltext="kind IN ('run', 'submit')",
            name="kind",
        ),
        CheckConstraint(
            sqltext=(
                "verdict IN ('accepted', 'wrong_answer', 'runtime_error', 'timeout', "
                "'memory_exceeded', 'syntax_error', 'runner_error')"
            ),
            name="verdict",
        ),
        CheckConstraint(
            sqltext="passed_count >= 0",
            name="passed_count",
        ),
        CheckConstraint(
            sqltext="passed_count <= total_count",
            name="total_count",
        ),
        CheckConstraint(
            sqltext="(kind = 'submit') = (hidden_summary IS NOT NULL)",
            name="hidden_summary",
        ),
        Index(
            "ix_attempts_user_id_exercise_slug_id",
            "user_id",
            "exercise_slug",
            "id",
        ),
        Index(
            "ix_attempts_user_id_id",
            "user_id",
            "id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Identity(),
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            column="users.id",
            ondelete="CASCADE",
        ),
    )
    exercise_slug: Mapped[str] = mapped_column(String(length=100))
    kind: Mapped[str] = mapped_column(String(length=10))
    code: Mapped[str] = mapped_column(Text)
    verdict: Mapped[str] = mapped_column(String(length=20))
    passed_count: Mapped[int]
    total_count: Mapped[int]
    # json, not jsonb: jsonb re-sorts object keys, which would lose the signature
    # order of the arguments.
    sample_results: Mapped[list[dict[str, Any]]] = mapped_column(JSON)
    # none_as_null: None is stored as SQL NULL, not as the JSON value null.
    hidden_summary: Mapped[dict[str, Any] | None] = mapped_column(
        JSONB(none_as_null=True)
    )
    duration_ms: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class TutorMessage(Base):
    """One message of a user's tutor conversation about an exercise.

    Attributes:
        id: Surrogate primary key, also the order of the conversation.
        user_id: The owner; their conversations go when they do.
        exercise_slug: Folder name under exercises/.
        role: "user" or "assistant".
        action: The tutor action the message belongs to.
        content: The message text.
        created_at: When the row was inserted, set by the database.
    """

    __tablename__ = "tutor_messages"
    __table_args__ = (
        CheckConstraint(
            sqltext="role IN ('user', 'assistant')",
            name="role",
        ),
        CheckConstraint(
            sqltext="action IN ('hint', 'review', 'mock', 'chat', 'solution')",
            name="action",
        ),
        Index(
            "ix_tutor_messages_user_id_exercise_slug_id",
            "user_id",
            "exercise_slug",
            "id",
        ),
    )

    id: Mapped[int] = mapped_column(
        Identity(),
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            column="users.id",
            ondelete="CASCADE",
        ),
    )
    exercise_slug: Mapped[str] = mapped_column(String(length=100))
    role: Mapped[str] = mapped_column(String(length=10))
    action: Mapped[str] = mapped_column(String(length=20))
    content: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )


class TimedRun(Base):
    """One timed test of an exercise.

    A test that ran over its limit may keep a null ``finished_at`` until the user
    starts another, so "open" also means that the limit has not passed.

    Attributes:
        id: Surrogate primary key, also the order the tests were started in.
        user_id: The owner; their tests go when they do.
        exercise_slug: Folder name under exercises/.
        time_limit_seconds: The limit the user chose.
        started_at: When the clock started, set by the database.
        finished_at: When the test ended, or None while it is open.
        outcome: "solved" or "not_finished", or None while it is open.
    """

    __tablename__ = "timed_runs"
    __table_args__ = (
        CheckConstraint(
            sqltext="time_limit_seconds > 0",
            name="time_limit_seconds",
        ),
        CheckConstraint(
            sqltext="outcome IN ('solved', 'not_finished')",
            name="outcome",
        ),
        CheckConstraint(
            sqltext="(finished_at IS NULL) = (outcome IS NULL)",
            name="finished_at",
        ),
        Index(
            "ix_timed_runs_user_id_exercise_slug_id",
            "user_id",
            "exercise_slug",
            "id",
        ),
        # At most one open test per user.
        Index(
            "uq_timed_runs_user_id_open",
            "user_id",
            unique=True,
            postgresql_where=text(text="finished_at IS NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(
        Identity(),
        primary_key=True,
    )
    user_id: Mapped[int] = mapped_column(
        ForeignKey(
            column="users.id",
            ondelete="CASCADE",
        ),
    )
    exercise_slug: Mapped[str] = mapped_column(String(length=100))
    time_limit_seconds: Mapped[int]
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
    )
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    outcome: Mapped[str | None] = mapped_column(String(length=20))
