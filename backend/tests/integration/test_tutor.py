"""Tutor conversations over real rows, with the provider stubbed."""

from pathlib import Path
from typing import Any

import pytest
from sqlalchemy import (
    Engine,
    func,
    select,
)

from exceptions import TutorFailedError
from repositories import user as user_repository
from repositories.database import session_scope
from repositories.models import TutorMessage as TutorMessageRow
from services import (
    attempts,
    tutor,
)
from services.catalog import (
    Catalog,
    load_catalog,
)
from services.models import (
    ChatMessage,
    Kind,
    SandboxOutput,
    TutorAction,
    TutorMessage,
    TutorSettings,
)
from tests.helpers import (
    HIDDEN_SENTINEL,
    FakeSandbox,
    ok_result,
    write_exercise,
)

SETTINGS = TutorSettings(
    base_url="https://llm.example.com/v1",
    model="m",
    api_key="k",
)


class FakeProvider:
    """Stands in for ``tutor._complete``, recording each request."""

    def __init__(self, engine: Engine) -> None:
        self.engine = engine
        self.requests: list[list[ChatMessage]] = []
        self.error: TutorFailedError | None = None

    def __call__(
        self,
        settings: TutorSettings,
        messages: list[ChatMessage],
    ) -> str:
        # No database connection is held while the provider works.
        assert self.engine.pool.checkedout() == 0  # type: ignore[attr-defined]
        self.requests.append(messages)
        if self.error is not None:
            raise self.error
        return f"Answer {len(self.requests)}"

    def sent(self, index: int = -1) -> str:
        return "\n".join(message["content"] for message in self.requests[index])


@pytest.fixture
def catalog(tmp_path: Path) -> Catalog:
    """The ``echo`` and ``other`` exercises."""
    for slug in ("echo", "other"):
        write_exercise(
            root=tmp_path,
            slug=slug,
        )
    return load_catalog(root=tmp_path)


@pytest.fixture
def provider(
    engine: Engine,
    monkeypatch: pytest.MonkeyPatch,
) -> FakeProvider:
    fake = FakeProvider(engine=engine)
    monkeypatch.setattr(
        target=tutor,
        name="_complete",
        value=fake,
    )
    return fake


def _user(
    engine: Engine,
    email: str = "ada@example.com",
) -> int:
    with session_scope(engine=engine) as session:
        return user_repository.create_user(
            session=session,
            email=email,
            password_hash="not-a-real-hash",
        ).id


def _ask(
    engine: Engine,
    catalog: Catalog,
    user_id: int,
    action: TutorAction = "hint",
    message: str | None = None,
    code: str = "def echo(value): return value",
    slug: str = "echo",
) -> list[TutorMessage]:
    return tutor.ask(
        engine=engine,
        settings=SETTINGS,
        user_id=user_id,
        exercise=catalog.get(slug=slug),
        action=action,
        code=code,
        message=message,
    )


def _conversation(
    engine: Engine,
    user_id: int,
    slug: str = "echo",
) -> list[tuple[str, str, str]]:
    with session_scope(engine=engine) as session:
        return [
            (message.role, message.action, message.content)
            for message in tutor.conversation(
                session=session,
                user_id=user_id,
                slug=slug,
            )
        ]


def _judge(
    engine: Engine,
    catalog: Catalog,
    user_id: int,
    kind: Kind,
    code: str,
) -> None:
    values: list[Any] = [1, "a"]
    if kind == "submit":
        values += [2, HIDDEN_SENTINEL, [3]]
    attempts.judge_and_record(
        engine=engine,
        sandbox=FakeSandbox(
            outputs=[
                SandboxOutput(
                    results=[
                        ok_result(
                            index=index,
                            value=value,
                            stdout=f"printed {value}",
                        )
                        for index, value in enumerate(values)
                    ],
                    ended="exited",
                )
            ]
        ),
        user_id=user_id,
        exercise=catalog.get(slug="echo"),
        kind=kind,
        code=code,
    )


def test_ask_saves_the_question_and_the_answer_in_order(
    engine: Engine,
    catalog: Catalog,
    provider: FakeProvider,
) -> None:
    user_id = _user(engine=engine)
    saved = _ask(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
    )
    assert [(m.role, m.content) for m in saved] == [
        ("user", "Give me a hint."),
        ("assistant", "Answer 1"),
    ]
    assert saved[0].id < saved[1].id
    _ask(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        action="chat",
        message="Why?",
    )
    assert _conversation(engine=engine, user_id=user_id) == [
        ("user", "hint", "Give me a hint."),
        ("assistant", "hint", "Answer 1"),
        ("user", "chat", "Why?"),
        ("assistant", "chat", "Answer 2"),
    ]
    # The second request carries the first exchange.
    roles = [message["role"] for message in provider.requests[1]]
    assert roles == ["system", "user", "assistant", "user"]


def test_a_mock_interview_goes_on_in_later_chats_until_cleared(
    engine: Engine,
    catalog: Catalog,
    provider: FakeProvider,
) -> None:
    user_id = _user(engine=engine)

    def chat() -> str:
        _ask(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
            action="chat",
            message="My answer.",
        )
        return provider.requests[-1][0]["content"]

    assert "one question at a time" not in chat()
    _ask(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        action="mock",
    )
    assert "one question at a time" in chat()
    assert "one question at a time" in chat()
    with session_scope(engine=engine) as session:
        tutor.clear(
            session=session,
            user_id=user_id,
            slug="echo",
        )
    assert "one question at a time" not in chat()


def test_the_tutor_sees_the_latest_sample_results_and_nothing_hidden(
    engine: Engine,
    catalog: Catalog,
    provider: FakeProvider,
) -> None:
    user_id = _user(engine=engine)
    _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        kind="run",
        code="old = 1",
    )
    _judge(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        kind="submit",
        code="submitted = 1",
    )
    _ask(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        action="review",
        code="submitted = 1",
    )
    sent = provider.sent()
    assert "Results of my last sample tests:" in sent
    assert "Sample 2: passed\necho('a')\nExpected: 'a'\nReturned: 'a'" in sent
    assert "Printed: printed a" in sent
    assert HIDDEN_SENTINEL not in sent
    assert "printed 2" not in sent
    assert "Sample 3" not in sent


def test_a_syntax_error_reaches_the_tutor_with_its_line(
    engine: Engine,
    catalog: Catalog,
    provider: FakeProvider,
) -> None:
    user_id = _user(engine=engine)
    attempts.judge_and_record(
        engine=engine,
        sandbox=FakeSandbox(),
        user_id=user_id,
        exercise=catalog.get(slug="echo"),
        kind="run",
        code="x = 1\ndef (",
    )
    _ask(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        code="x = 1\ndef (",
    )
    assert "the code had a syntax error on line 2 (" in provider.sent()


def test_a_provider_failure_saves_nothing(
    engine: Engine,
    catalog: Catalog,
    provider: FakeProvider,
) -> None:
    user_id = _user(engine=engine)
    provider.error = TutorFailedError(reason="the provider returned an error")
    with pytest.raises(TutorFailedError):
        _ask(
            engine=engine,
            catalog=catalog,
            user_id=user_id,
        )
    assert _conversation(engine=engine, user_id=user_id) == []


def test_conversations_belong_to_one_user_and_one_exercise(
    engine: Engine,
    catalog: Catalog,
    provider: FakeProvider,
) -> None:
    ada = _user(engine=engine)
    bob = _user(
        engine=engine,
        email="bob@example.com",
    )
    _ask(engine=engine, catalog=catalog, user_id=ada)
    _ask(engine=engine, catalog=catalog, user_id=ada, slug="other")
    _ask(engine=engine, catalog=catalog, user_id=bob)
    assert len(_conversation(engine=engine, user_id=ada)) == 2
    with session_scope(engine=engine) as session:
        tutor.clear(
            session=session,
            user_id=ada,
            slug="echo",
        )
    assert _conversation(engine=engine, user_id=ada) == []
    assert len(_conversation(engine=engine, user_id=ada, slug="other")) == 2
    assert len(_conversation(engine=engine, user_id=bob)) == 2
    # Bob's first request never carried Ada's messages.
    assert [message["role"] for message in provider.requests[2]] == ["system", "user"]


def test_nul_characters_are_stored_as_replacement_characters(
    engine: Engine,
    catalog: Catalog,
    provider: FakeProvider,
) -> None:
    user_id = _user(engine=engine)
    _ask(
        engine=engine,
        catalog=catalog,
        user_id=user_id,
        action="chat",
        message="a\0b",
        code="x = '\0'",
    )
    assert _conversation(engine=engine, user_id=user_id)[0][2] == "a\ufffdb"
    assert "\0" not in provider.sent()
    with session_scope(engine=engine) as session:
        count = session.scalar(statement=select(func.count(TutorMessageRow.id)))
    assert count == 2
