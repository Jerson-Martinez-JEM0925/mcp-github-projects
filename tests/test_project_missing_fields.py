"""project_missing_fields: configurable field titles and unknown fields reported apart."""

from __future__ import annotations

import pytest

from tools.meta import capability_suite
from tools.meta.capability_suite import ProjectMissingFieldsInput, project_missing_fields

ITEMS = [
    # `gh project item-list` keys custom fields by title with the first letter lower-cased.
    {"id": "1", "title": "Complete", "status": "Todo", "prioridad": "High", "estimación (h)": 3},
    {"id": "2", "title": "No priority", "status": "Todo"},
    {"id": "3", "title": "Nothing", "content": {}},
    {"id": "4", "title": "Emoji", "status": "Done", "📊 Prioridad": "Low"},
]


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def board(monkeypatch):
    async def fake_client(*_args, **_kwargs):
        return object()

    async def fake_items(_client, _limit, _project_number=None):
        return ITEMS

    monkeypatch.setattr(capability_suite, "_client", fake_client)
    monkeypatch.setattr(capability_suite, "_project_items", fake_items)


@pytest.mark.anyio
async def test_custom_field_titles_are_matched_case_insensitively(board):
    result = await project_missing_fields(ProjectMissingFieldsInput(fields=["Status", "Prioridad"]))
    data = result["data"]
    assert data["unknown_fields"] == []
    assert {row["id"]: row["missing"] for row in data["items"]} == {"2": ["Prioridad"], "3": ["Status", "Prioridad"]}
    assert data["count"] == 2


@pytest.mark.anyio
async def test_field_absent_from_the_whole_board_is_unknown_not_missing(board):
    result = await project_missing_fields(ProjectMissingFieldsInput())
    data = result["data"]
    assert data["fields"] == ["Status", "Priority"]
    assert data["unknown_fields"] == ["Priority"]
    assert {row["id"]: row["missing"] for row in data["items"]} == {"3": ["Status"]}


@pytest.mark.anyio
async def test_field_titles_with_spaces_and_symbols(board):
    result = await project_missing_fields(ProjectMissingFieldsInput(fields=["Estimación (h)"]))
    data = result["data"]
    assert data["unknown_fields"] == []
    assert sorted(row["id"] for row in data["items"]) == ["2", "3", "4"]


def test_item_field_key_ignores_a_leading_emoji():
    assert capability_suite._item_field_key({"📊 Prioridad": "Low"}, "Prioridad") == "📊 Prioridad"
    assert capability_suite._item_field_key({"prioridad": "Low"}, "Prioridad") == "prioridad"
    assert capability_suite._item_field_key({"status": "Done"}, "Priority") is None
