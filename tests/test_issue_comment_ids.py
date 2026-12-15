"""list_issue_comments and search_issue_comments return the numeric comment_id that edit_issue_comment takes."""

from __future__ import annotations

import pytest

from tools.meta import capability_suite
from tools.meta.capability_suite import CommentSearchInput, IssueNumberInput, list_issue_comments, search_issue_comments

COMMENTS = [
    {"id": "IC_kwDOAAA", "body": "First note", "url": "https://github.com/o/r/issues/7#issuecomment-123456"},
    {"id": "IC_kwDOBBB", "body": "No url"},
    "legacy string comment",
]


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


@pytest.fixture
def issue(monkeypatch):
    async def fake_client(*_args, **_kwargs):
        return object()

    async def fake_view(_client, number):
        return {"number": number, "title": "t", "comments": COMMENTS}

    async def fake_list(_client, _params):
        return [{"number": 7, "title": "t", "comments": COMMENTS}]

    monkeypatch.setattr(capability_suite, "_client", fake_client)
    monkeypatch.setattr(capability_suite, "_issue_view", fake_view)
    monkeypatch.setattr(capability_suite, "_issue_list", fake_list)


@pytest.mark.anyio
async def test_list_adds_numeric_comment_id_from_url(issue):
    data = (await list_issue_comments(IssueNumberInput(issue_number=7)))["data"]
    first, second, third = data["comments"]
    assert first["comment_id"] == 123456
    assert first["id"] == "IC_kwDOAAA"
    assert "comment_id" not in second
    assert third == "legacy string comment"
    assert data["count"] == 3


@pytest.mark.anyio
async def test_search_matches_carry_comment_id(issue):
    data = (await search_issue_comments(CommentSearchInput(query="first")))["data"]
    assert data["count"] == 1
    assert data["matches"][0]["comment"]["comment_id"] == 123456


def test_source_comments_are_not_mutated():
    capability_suite._with_comment_ids(COMMENTS)
    assert "comment_id" not in COMMENTS[0]
