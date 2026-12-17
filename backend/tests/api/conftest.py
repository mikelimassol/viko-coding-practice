"""Provide a FastAPI client with a stand-in frontend export and no database."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from main import create_app
from tests.helpers import UNUSED_DATABASE_URL


@pytest.fixture
def frontend_export(tmp_path: Path) -> Path:
    """Write a minimal static export with the pages FastAPI must serve."""
    out = tmp_path / "out"
    (out / "problem").mkdir(parents=True)
    (out / "index.html").write_text(data="<h1>Problems</h1>")
    (out / "problem" / "index.html").write_text(data="<h1>Workspace</h1>")
    (out / "404.html").write_text(data="<h1>Page not found</h1>")
    return out


@pytest.fixture
def app(frontend_export: Path) -> FastAPI:
    """Build the app on a database URL that nothing answers."""
    return create_app(
        frontend_export=frontend_export,
        database_url=UNUSED_DATABASE_URL,
    )


@pytest.fixture
def client(app: FastAPI) -> Iterator[TestClient]:
    """A client of the app, with startup and shutdown run around the test."""
    with TestClient(app=app) as test_client:
        yield test_client
