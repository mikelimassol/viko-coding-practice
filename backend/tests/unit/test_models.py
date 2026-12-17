"""The shared camelCase base model."""

import pytest

from services.models import CamelModel


class _Example(CamelModel):
    time_limit_ms: int


@pytest.mark.parametrize(
    argnames="name",
    argvalues=["timeLimitMs", "time_limit_ms"],
)
def test_reads_either_spelling_and_writes_camel_case(name: str) -> None:
    example = _Example.model_validate(obj={name: 2000})
    assert example.time_limit_ms == 2000
    assert example.model_dump() == {"timeLimitMs": 2000}
