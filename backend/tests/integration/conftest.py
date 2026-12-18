"""Run persistence tests against a throwaway PostgreSQL in Docker."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from main import create_app


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Mark every test in this directory as an integration test.

    Args:
        items: Collected tests, updated in place.
    """
    for item in items:
        if item.path.is_relative_to(Path(__file__).parent):
            item.add_marker(marker=pytest.mark.integration)


@pytest.fixture
def client(
    engine: Engine,
    database_url: str,
    tmp_path: Path,
) -> Iterator[TestClient]:
    """A client of the whole app on the migrated test database."""
    app = create_app(
        frontend_export=tmp_path,
        database_url=database_url,
    )
    with TestClient(app=app) as test_client:
        yield test_client


@pytest.fixture
def open_client(client: TestClient) -> TestClient:
    """The ``client``, with ALLOW_SIGNUP set so sign-up never closes."""
    client.app.state.allow_sign_up = True  # type: ignore[attr-defined]
    return client
