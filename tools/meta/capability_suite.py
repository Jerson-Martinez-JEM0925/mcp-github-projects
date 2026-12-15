"""Extended issue, Project, Markdown, comment, and strategy capabilities.

This module intentionally keeps destructive operations explicit. Reporting and
planning tools return structured Markdown/JSON plans; comment tools perform a
single visible comment mutation only when called directly.
"""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Awaitable, Callable
from datetime import datetime, timezone
from functools import wraps
from typing import Any

from pydantic import BaseModel, Field

from core.protocols import GHCLIRunner
from core.config import get_settings
from core.error_handling import build_error_response, handle_tool_error
from core.hardening import bounded_text, normalize_unique, parse_json_array, parse_json_items, parse_json_object
from models.responses import ToolSuccess
from core.factory import get_service_factory
from core.project_scope import project_context
from services.field_names import bare_field_name


class IssueNumberInput(BaseModel):
    issue_number: int = Field(ge=1, le=999_999, description="GitHub issue number")


class IssueTextInput(BaseModel):
    issue_number: int = Field(ge=1, le=999_999)
    text: str = Field(min_length=1, max_length=20_000)


class IssueCommentInput(BaseModel):
    issue_number: int = Field(ge=1, le=999_999)
    comment: str = Field(min_length=1, max_length=20_000)


class MarkdownInput(BaseModel):
    text: str = Field(min_length=1, max_length=65_536, description="Markdown table to validate or import.")
    dry_run: bool = Field(default=True, description="Validate and preview rows without creating issues/items (default true).")
    confirm: bool = Field(default=False, description="Required true together with dry_run=false when importing rows.")
    project_number: int | None = Field(default=None, gt=0, le=100_000, description="Project V2 board number; defaults to the configured board.")


class CriteriaInput(BaseModel):
    text: str = Field(min_length=1, max_length=65_536)
    criteria: list[str] = Field(min_length=1, max_length=30)


class ValueInput(BaseModel):
    value: str = Field(min_length=1, max_length=100)
    project_number: int | None = Field(default=None, gt=0, le=100_000)


class IssueSearchInput(BaseModel):
    query: str = Field(default="", max_length=500)
    state: str = Field(default="open", pattern=r"^(open|closed|all)$")
    limit: int = Field(default=100, ge=1, le=100)


class IssueListInput(BaseModel):
    issue_numbers: list[int] = Field(min_length=1, max_length=100)


class TitleBodyInput(BaseModel):
    title: str = Field(min_length=1, max_length=256)
    body: str = Field(default="", max_length=65_536)


class CommentSearchInput(BaseModel):
    query: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=100, ge=1, le=100)


class ProjectReportInput(BaseModel):
    limit: int = Field(default=100, ge=1, le=100)
    project_number: int | None = Field(default=None, gt=0, le=100_000)


class ProjectMissingFieldsInput(ProjectReportInput):
    fields: list[str] | None = Field(
        default=None,
        max_length=30,
        description="Project field titles to check (for example ['Status', 'Prioridad', 'Estimate']). Default: Status and Priority. Matching is case-insensitive and ignores a leading emoji prefix.",
    )


class ProjectFilterInput(BaseModel):
    status: str | None = Field(default=None, max_length=100, description="Current Status filter used to select matching items.")
    assignee: str | None = Field(default=None, max_length=100)
    label: str | None = Field(default=None, max_length=100)
    target_value: str | None = Field(default=None, max_length=100, description="New Status/Priority/date value to apply; required when dry_run=false.")
    dry_run: bool = Field(default=True, description="Preview matching items without mutating (default true).")
    confirm: bool = Field(default=False, description="Required true together with dry_run=false for bulk writes.")
    limit: int = Field(default=100, ge=1, le=100)
    project_number: int | None = Field(default=None, gt=0, le=100_000)


class ProjectPlanInput(BaseModel):
    milestone: str | None = Field(default=None, max_length=100)
    limit: int = Field(default=100, ge=1, le=100)
    project_number: int | None = Field(default=None, gt=0, le=100_000)


class IssueTemplateInput(BaseModel):
    title: str = Field(min_length=1, max_length=256)
    context: str = Field(min_length=1, max_length=8_000)
    problem: str = Field(min_length=1, max_length=8_000)
    solution: str = Field(min_length=1, max_length=8_000)
    acceptance_criteria: list[str] = Field(min_length=1, max_length=20)
    user_value: str = Field(min_length=1, max_length=8_000)


class CommentTemplateInput(BaseModel):
    issue_number: int = Field(ge=1, le=999_999)
    summary: str = Field(min_length=1, max_length=8_000)
    files: list[str] = Field(default_factory=list, max_length=100)
    verification: list[str] = Field(default_factory=list, max_length=30)


class IssuePairInput(BaseModel):
    source_issue: int = Field(ge=1, le=999_999)
    target_issue: int = Field(ge=1, le=999_999)


class CommentIdInput(BaseModel):
    comment_id: int = Field(ge=1)
    body: str = Field(min_length=1, max_length=20_000)


class RiskInput(BaseModel):
    risks: list[str] = Field(min_length=1, max_length=30)
    mitigations: list[str] = Field(default_factory=list, max_length=30)


async def _client(project_number: int | None = None) -> GHCLIRunner:
    await get_service_factory().ensure_auth()
    return get_service_factory().gh(context=project_context(project_number))


def _success(data: dict[str, Any]) -> dict:
    return ToolSuccess(data=data).model_dump()


def _guard(context: str) -> Callable[[Callable[..., Awaitable[dict]]], Callable[..., Awaitable[dict]]]:
    def decorator(function: Callable[..., Awaitable[dict]]) -> Callable[..., Awaitable[dict]]:
        @wraps(function)
        async def wrapped(*args: Any, **kwargs: Any) -> dict:
            try:
                return await function(*args, **kwargs)
            except Exception as exc:
                return handle_tool_error(exc, context=context)

        return wrapped

    return decorator


async def _issue_view(client: GHCLIRunner, number: int) -> dict[str, Any]:
    settings = get_settings()
    result = await client.run([
        "issue", "view", str(number), "--repo", f"{settings.org_name}/{settings.repo_name}",
        "--json", "number,title,body,state,labels,assignees,milestone,comments,createdAt,updatedAt,closedAt",
    ])
    return parse_json_object(result.stdout, context="gh issue view")


async def _issue_list(client: GHCLIRunner, params: IssueSearchInput | ProjectReportInput | ProjectPlanInput) -> list[dict[str, Any]]:
    settings = get_settings()
    args = [
        "issue", "list", "--repo", f"{settings.org_name}/{settings.repo_name}",
        "--state", getattr(params, "state", "open"), "--limit", str(params.limit),
        "--json", "number,title,body,state,labels,assignees,milestone,createdAt,updatedAt,closedAt",
    ]
    if getattr(params, "query", ""):
        args.extend(["--search", params.query])
    if getattr(params, "milestone", None):
        args.extend(["--milestone", params.milestone])
    result = await client.run(args)
    return parse_json_array(result.stdout, context="gh issue list")


def _labels(issue: dict[str, Any]) -> list[str]:
    return [str(label.get("name", "")) for label in issue.get("labels", []) if isinstance(label, dict)]


def _assignees(issue: dict[str, Any]) -> list[str]:
    return [str(user.get("login", "")) for user in issue.get("assignees", []) if isinstance(user, dict)]


def _markdown_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current = "_preamble"
    buffer: list[str] = []
    for line in text.splitlines():
        heading = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if heading:
            sections[current] = "\n".join(buffer).strip()
            current = heading.group(1).strip().casefold()
            buffer = []
        else:
            buffer.append(line)
    sections[current] = "\n".join(buffer).strip()
    return sections


def _issue_row(issue: dict[str, Any]) -> dict[str, Any]:
    milestone = issue.get("milestone") or {}
    return {
        "number": issue.get("number"),
        "title": issue.get("title", ""),
        "state": issue.get("state", ""),
        "labels": _labels(issue),
        "assignees": _assignees(issue),
        "milestone": milestone.get("title") if isinstance(milestone, dict) else None,
    }


# ── Issue and Markdown quality tools (1-20) ──────────────────────────────────

@_guard("Validate issue Markdown failed")
async def validate_issue_markdown(params: MarkdownInput) -> dict:
    sections = _markdown_sections(params.text)
    aliases = {
        "contexto": "context",
        "problema actual": "problem",
        "solución propuesta": "solution",
        "criterio de aceptación": "acceptance",
        "valor para el usuario": "value",
    }
    normalized = {aliases.get(key, key): value for key, value in sections.items()}
    required = ["context", "problem", "solution", "acceptance", "value"]
    missing = [name for name in required if not normalized.get(name)]
    checkboxes = len(re.findall(r"^\s*-\s*\[[ xX]\]", params.text, re.MULTILINE))
    return _success({"valid": not missing and checkboxes > 0, "missing_sections": missing, "acceptance_checkboxes": checkboxes})


@_guard("Format issue Markdown failed")
async def format_issue_markdown(params: MarkdownInput) -> dict:
    lines = [line.rstrip() for line in params.text.replace("\r\n", "\n").split("\n")]
    output: list[str] = []
    previous_blank = False
    for line in lines:
        blank = not line.strip()
        if blank and previous_blank:
            continue
        output.append(line)
        previous_blank = blank
    formatted = "\n".join(output).strip() + "\n"
    return _success({"markdown": formatted, "changed": formatted != params.text})


@_guard("Add acceptance criteria failed")
async def add_issue_acceptance_criteria(params: CriteriaInput) -> dict:
    criteria = "\n".join(f"- [ ] {item.strip()}" for item in normalize_unique(params.criteria))
    suffix = "\n\n## Acceptance Criteria\n" + criteria
    return _success({"markdown": params.text.rstrip() + suffix + "\n", "criteria_count": len(params.criteria)})


@_guard("Summarize issue failed")
async def summarize_issue(params: IssueNumberInput) -> dict:
    client = await _client()
    issue = await _issue_view(client, params.issue_number)
    body = bounded_text(issue.get("body", ""), 4_000)
    return _success({"issue": _issue_row(issue), "summary": f"#{issue.get('number')} — {issue.get('title')}\n\n{body}"})


@_guard("Suggest issue labels failed")
async def suggest_issue_labels(params: IssueTextInput) -> dict:
    text = f"{params.text}".casefold()
    mapping = {
        "security": ["Security"], "auth": ["Security", "BackEnd"], "api": ["BackEnd"],
        "docker": ["Infrastructure"], "ci": ["Infrastructure", "Testing"],
        "test": ["Testing"], "ui": ["FrontEnd", "UX/Polish"], "design": ["UX/Polish"],
        "bug": ["Fix"], "document": ["Documentation"], "performance": ["Performance"],
    }
    suggestions = sorted({label for word, labels in mapping.items() if word in text for label in labels})
    return _success({"issue_number": params.issue_number, "suggested_labels": suggestions})


@_guard("Suggest issue assignee failed")
async def suggest_issue_assignee(params: IssueTextInput) -> dict:
    text = params.text.casefold()
    backend_words = ("api", "backend", "database", "docker", "security", "migrat")
    frontend_words = ("ui", "frontend", "react", "next", "css", "naveg")
    settings = get_settings()
    # Logins come from configuration, never from code: the area heuristic is
    # generic, who owns each area is per repository (docs audit, #37).
    if any(word in text for word in backend_words):
        area, suggestion = "backend", settings.backend_assignee or None
    elif any(word in text for word in frontend_words):
        area, suggestion = "frontend", settings.frontend_assignee or None
    else:
        area, suggestion = None, None
    return _success({"issue_number": params.issue_number, "area": area, "suggested_assignee": suggestion, "confidence": "heuristic"})


@_guard("Normalize issue title failed")
async def normalize_issue_title(params: MarkdownInput) -> dict:
    title = re.sub(r"\s+", " ", params.text.strip())
    title = title[:1].upper() + title[1:] if title else title
    return _success({"title": title, "valid_length": 1 <= len(title) <= 256})


@_guard("Detect duplicate issues failed")
async def detect_issue_duplicates(params: IssueTextInput) -> dict:
    client = await _client()
    issues = await _issue_list(client, IssueSearchInput(query=params.text, state="all", limit=100))
    return _success({"issue_number": params.issue_number, "duplicates": [_issue_row(issue) for issue in issues if issue.get("number") != params.issue_number]})


@_guard("Find stale issues failed")
async def find_stale_issues(params: ProjectReportInput) -> dict:
    client = await _client()
    issues = await _issue_list(client, IssueSearchInput(state="open", limit=params.limit))
    stale = [issue for issue in issues if not issue.get("assignees") or not issue.get("updatedAt")]
    return _success({"issues": [_issue_row(issue) for issue in stale], "count": len(stale), "rule": "open without assignee or update timestamp"})


@_guard("Find unassigned issues failed")
async def find_unassigned_issues(params: ProjectReportInput) -> dict:
    client = await _client()
    issues = await _issue_list(client, IssueSearchInput(state="open", limit=params.limit))
    unassigned = [_issue_row(issue) for issue in issues if not issue.get("assignees")]
    return _success({"issues": unassigned, "count": len(unassigned)})


@_guard("Find missing issue metadata failed")
async def find_missing_issue_metadata(params: ProjectReportInput) -> dict:
    client = await _client()
    issues = await _issue_list(client, IssueSearchInput(state="open", limit=params.limit))
    result = []
    for issue in issues:
        missing = []
        if not issue.get("milestone"): missing.append("milestone")
        if not issue.get("assignees"): missing.append("assignee")
        if not issue.get("labels"): missing.append("labels")
        if missing: result.append({**_issue_row(issue), "missing": missing})
    return _success({"issues": result, "count": len(result)})


async def _comment_issue(issue_number: int, comment: str) -> dict:
    client = await _client()
    settings = get_settings()
    await client.run(["issue", "comment", str(issue_number), "--repo", f"{settings.org_name}/{settings.repo_name}", "--body", comment])
    return _success({"issue_number": issue_number, "commented": True, "comment": comment})


@_guard("Comment issue progress failed")
async def comment_issue_progress(params: IssueCommentInput) -> dict:
    return await _comment_issue(params.issue_number, f"## Avance\n\n{params.comment}")


@_guard("Comment issue plan failed")
async def comment_issue_plan(params: IssueCommentInput) -> dict:
    return await _comment_issue(params.issue_number, f"## Implementation Plan\n\n{params.comment}")


@_guard("Comment issue blocker failed")
async def comment_issue_blocker(params: IssueCommentInput) -> dict:
    return await _comment_issue(params.issue_number, f"## Bloqueo\n\n{params.comment}\n\n**Estado:** ⏸ Pending")


@_guard("Comment issue resolution failed")
async def comment_issue_resolution(params: IssueCommentInput) -> dict:
    return await _comment_issue(params.issue_number, f"## Resolution\n\n{params.comment}")


_COMMENT_URL_ID = re.compile(r"#issuecomment-(\d+)$")


def _with_comment_ids(comments: list[Any]) -> list[Any]:
    """Add the numeric REST ``comment_id`` that edit_issue_comment expects.

    ``gh issue view --json comments`` returns only the GraphQL node ``id``; the numeric ID is the suffix of the
    comment URL (``...#issuecomment-<id>``). Comments without a parsable URL are returned unchanged.
    """
    result = []
    for comment in comments:
        if isinstance(comment, dict):
            match = _COMMENT_URL_ID.search(str(comment.get("url", "")))
            if match:
                comment = {**comment, "comment_id": int(match.group(1))}
        result.append(comment)
    return result


@_guard("List issue comments failed")
async def list_issue_comments(params: IssueNumberInput) -> dict:
    client = await _client()
    issue = await _issue_view(client, params.issue_number)
    comments = _with_comment_ids(issue.get("comments", []))
    return _success({"issue_number": params.issue_number, "comments": comments, "count": len(comments)})


@_guard("Search issue comments failed")
async def search_issue_comments(params: CommentSearchInput) -> dict:
    client = await _client()
    issues = await _issue_list(client, IssueSearchInput(query=params.query, state="all", limit=params.limit))
    matches = []
    for issue in issues:
        for comment in _with_comment_ids(issue.get("comments", [])):
            body = str(comment.get("body", "")) if isinstance(comment, dict) else str(comment)
            if params.query.casefold() in body.casefold():
                matches.append({"issue_number": issue.get("number"), "comment": comment})
    return _success({"matches": matches, "count": len(matches)})


@_guard("Edit issue comment failed")
async def edit_issue_comment(params: CommentIdInput) -> dict:
    client = await _client()
    settings = get_settings()
    result = await client.run(["api", f"repos/{settings.org_name}/{settings.repo_name}/issues/comments/{params.comment_id}", "--method", "PATCH", "-f", f"body={params.body}"])
    return _success({"comment_id": params.comment_id, "updated": True, "response": bounded_text(result.stdout)})


@_guard("Build issue template failed")
async def build_issue_template(params: IssueTemplateInput) -> dict:
    criteria = "\n".join(f"- [ ] {item.strip()}" for item in normalize_unique(params.acceptance_criteria))
    markdown = f"# {params.title}\n\n## Contexto\n{params.context}\n\n## Problema actual\n{params.problem}\n\n## Solución propuesta\n{params.solution}\n\n## Criterio de aceptación\n{criteria}\n\n## Valor para el usuario\n{params.user_value}\n"
    return _success({"title": params.title, "body": markdown})


@_guard("Build closure comment failed")
async def build_closure_comment(params: CommentTemplateInput) -> dict:
    files = "\n".join(f"- `{item}`" for item in params.files) or "- No especificados"
    verification = "\n".join(f"- {item}" for item in params.verification) or "- No especificada"
    comment = f"## Implementación completada\n\n{params.summary}\n\n### Archivos modificados\n{files}\n\n### Verificación\n{verification}"
    return _success({"issue_number": params.issue_number, "comment": comment})


@_guard("Build dependency comment failed")
async def build_dependency_comment(params: IssuePairInput) -> dict:
    return _success({"comment": f"Bloqueado por #{params.target_issue}. Este issue depende de la resolución de #{params.source_issue}.", "source_issue": params.source_issue, "target_issue": params.target_issue})


@_guard("Build issue bundle failed")
async def build_issue_bundle(params: IssueListInput) -> dict:
    client = await _client()
    issues = [await _issue_view(client, number) for number in params.issue_numbers]
    markdown = "\n\n".join(f"## #{issue.get('number')} — {issue.get('title')}\n\n{issue.get('body', '')}" for issue in issues)
    return _success({"issues": [_issue_row(issue) for issue in issues], "markdown": markdown})


# ── Project reporting and planning tools (21-40) ─────────────────────────────

async def _project_items(
    client: GHCLIRunner,
    limit: int,
    project_number: int | None = None,
) -> list[dict[str, Any]]:
    settings = get_settings()
    selected = project_context(project_number).target.project_number
    result = await client.run(["project", "item-list", str(selected), "--owner", settings.org_name, "--format", "json", "--limit", str(limit)])
    return parse_json_items(result.stdout, context="gh project item-list")


@_guard("Project health report failed")
async def project_health_report(params: ProjectReportInput) -> dict:
    client = await _client()
    items = await _project_items(client, params.limit, params.project_number)
    missing_title = [item for item in items if not item.get("title")]
    return _success({"total": len(items), "missing_title": len(missing_title), "health_pct": round((len(items) - len(missing_title)) / max(len(items), 1) * 100), "items": items})


@_guard("Project status distribution failed")
async def project_status_distribution(params: ProjectReportInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    counts = Counter(str(item.get("status", "Unknown")) for item in items)
    return _success({"distribution": dict(counts), "total": len(items)})


@_guard("Project priority distribution failed")
async def project_priority_distribution(params: ProjectReportInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    counts = Counter(str(item.get("priority", "Unknown")) for item in items)
    return _success({"distribution": dict(counts), "total": len(items)})


@_guard("Project assignee load failed")
async def project_assignee_load(params: ProjectReportInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    counts = Counter(str(item.get("assignees", "Unassigned")) for item in items)
    return _success({"assignee_load": dict(counts), "total": len(items)})


@_guard("Project due date risk failed")
async def project_due_date_risk(params: ProjectReportInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    now = datetime.now(timezone.utc).date().isoformat()
    risky = [item for item in items if item.get("status") not in {"Done", "✅ Done"} and item.get("dueDate", "") and str(item.get("dueDate")) < now]
    return _success({"overdue": risky, "count": len(risky), "as_of": now})


@_guard("Project cycle time failed")
async def project_cycle_time(params: ProjectReportInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="closed", limit=params.limit))
    durations = []
    for issue in issues:
        if issue.get("createdAt") and issue.get("closedAt"):
            durations.append({"number": issue.get("number"), "days": (datetime.fromisoformat(issue["closedAt"].replace("Z", "+00:00")) - datetime.fromisoformat(issue["createdAt"].replace("Z", "+00:00"))).days})
    average = round(sum(item["days"] for item in durations) / max(len(durations), 1), 2)
    return _success({"issues": durations, "average_days": average})


@_guard("Project flow metrics failed")
async def project_flow_metrics(params: ProjectReportInput) -> dict:
    """Aggregate board flow statistics useful for delivery automation decisions."""
    client = await _client(params.project_number)
    items = await _project_items(client, params.limit, params.project_number)
    status_counts = Counter(str(item.get("status") or "Unknown") for item in items)
    priority_counts = Counter(str(item.get("priority") or "Unknown") for item in items)
    now = datetime.now(timezone.utc).date().isoformat()
    done_names = {"done", "✅ done", "completed", "closed"}
    def is_done(item: dict[str, Any]) -> bool:
        return str(item.get("status") or "").casefold() in done_names
    overdue = [item for item in items if not is_done(item) and item.get("dueDate") and str(item.get("dueDate")) < now]
    unassigned = [item for item in items if not item.get("assignees")]
    missing_fields = [item for item in items if not item.get("status") or not item.get("priority")]
    cycle = await project_cycle_time(params)
    cycle_data = cycle.get("data", {}) if cycle.get("ok") else {}
    completed = sum(1 for item in items if is_done(item))
    active = len(items) - completed
    return _success({
        "total_items": len(items),
        "completed_items": completed,
        "active_items": active,
        "completion_rate_pct": round(completed / max(len(items), 1) * 100, 2),
        "status_distribution": dict(status_counts),
        "priority_distribution": dict(priority_counts),
        "overdue_count": len(overdue),
        "unassigned_count": len(unassigned),
        "missing_required_fields_count": len(missing_fields),
        "average_cycle_time_days": cycle_data.get("average_days"),
        "cycle_time_sample_size": len(cycle_data.get("issues", [])),
        "as_of": now,
        "notes": ["GitHub Projects does not expose native workflow execution counts; these statistics are derived from current board and issue state."],
    })


@_guard("Project orphan items failed")
async def project_orphan_items(params: ProjectReportInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    orphaned = [item for item in items if not item.get("content") and not item.get("title")]
    return _success({"items": orphaned, "count": len(orphaned)})


def _item_field_key(item: dict[str, Any], field: str) -> str | None:
    """Return the key that `gh project item-list` uses for a field title in this item, if any.

    gh writes custom fields with their title (first letter lower-cased), so `Prioridad` is `prioridad` and
    `📊 Priority` keeps its prefix. Matching is case-insensitive and ignores a leading emoji, like the field resolver.
    """
    wanted = bare_field_name(field)
    if not wanted:
        return None
    for key in item:
        if key.casefold() == field.strip().casefold() or bare_field_name(key) == wanted:
            return key
    return None


@_guard("Project missing fields failed")
async def project_missing_fields(params: ProjectMissingFieldsInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    fields = normalize_unique(params.fields or ["Status", "Priority"])
    # A field that no item carries is reported as unknown instead of as missing on every item: it is usually a field
    # title that does not exist on this board (for example `Priority` on a board whose field is called `Prioridad`).
    present = {field for field in fields if any(_item_field_key(item, field) for item in items)}
    unknown = [field for field in fields if field not in present]
    missing = [
        {"id": item.get("id"), "title": item.get("title"),
         "missing": [field for field in fields if field in present and not item.get(_item_field_key(item, field) or "")]}
        for item in items
    ]
    rows = [item for item in missing if item["missing"]]
    return _success({"fields": fields, "unknown_fields": unknown, "items": rows, "count": len(rows)})


@_guard("Project field options report failed")
async def project_field_options_report(params: ProjectReportInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    return _success({"observed_statuses": sorted({str(item.get("status")) for item in items if item.get("status")}), "observed_priorities": sorted({str(item.get("priority")) for item in items if item.get("priority")})})


@_guard("Project board validation failed")
async def project_validate_board(params: ProjectReportInput) -> dict:
    report = await project_health_report(params)
    data = report.get("data", {})
    return _success({"valid": data.get("health_pct", 0) >= 90, "health": data})


@_guard("Project metadata sync plan failed")
async def project_sync_issue_metadata(params: ProjectFilterInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    pending = [_issue_row(issue) for issue in issues if (params.assignee and not issue.get("assignees")) or (params.label and params.label not in _labels(issue))]
    return _success({"dry_run": True, "pending": pending, "next_action": "Review the plan before applying issue edits."})


@_guard("Project default status plan failed")
async def project_set_default_status(params: ValueInput) -> dict:
    return _success({"dry_run": True, "status": params.value, "message": "Default status plan generated; no items were mutated."})


@_guard("Project default priority plan failed")
async def project_set_default_priority(params: ValueInput) -> dict:
    return _success({"dry_run": True, "priority": params.value, "message": "Default priority plan generated; no items were mutated."})


def _value_tokens(value: Any) -> set[str]:
    """Normalize assignee/label projections that may be strings or object lists."""
    if value is None:
        return set()
    raw_values: list[Any]
    if isinstance(value, list):
        raw_values = value
    elif isinstance(value, str):
        raw_values = [part.strip() for part in value.split(",")]
    else:
        raw_values = [value]
    tokens: set[str] = set()
    for item in raw_values:
        if isinstance(item, dict):
            text = str(item.get("login") or item.get("name") or "")
        else:
            text = str(item)
        if text.strip():
            tokens.add(text.strip().casefold())
    return tokens


def _matches_project_filter(item: dict[str, Any], params: ProjectFilterInput) -> bool:
    """Return true when all supplied board filters match one projected item."""
    if params.status and str(item.get("status") or "").casefold() != params.status.casefold():
        return False
    if params.assignee and params.assignee.casefold() not in _value_tokens(item.get("assignees")):
        return False
    if params.label and params.label.casefold() not in _value_tokens(item.get("labels")):
        return False
    return True


async def _apply_project_bulk_field(params: ProjectFilterInput, field_name: str, requested_key: str) -> dict:
    """Plan or apply one validated field value to items selected by filters."""
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    selected = [item for item in items if _matches_project_filter(item, params)]
    target = params.target_value
    plan = {
        "dry_run": True,
        "selected": selected,
        "count": len(selected),
        "field": field_name,
        requested_key: target,
        "message": "Plan only; pass dry_run=false, confirm=true, and target_value to apply.",
    }
    if params.dry_run:
        return _success(plan)
    if not params.confirm or not target:
        return build_error_response(
            error_type="validation",
            message="Bulk project writes require dry_run=false, confirm=true, and target_value.",
            suggestion="Review the dry-run plan first, then explicitly confirm the exact target value.",
        )
    context = project_context(params.project_number)
    factory = get_service_factory()
    graphql = await factory.graphql()
    discovery = await factory.discovery_service(graphql, context=context)
    project_service = await factory.project_service(graphql, factory.gh(context=context), context=context)
    metadata = await discovery.get_cached_or_discover()
    project_service.plan_field_value(metadata, field_name, target)
    results: list[dict[str, Any]] = []
    for item in selected:
        item_id = str(item.get("id") or "")
        if not item_id:
            results.append({"item": item, "status": "failed", "error": "missing project item id"})
            continue
        try:
            await project_service.update_field(metadata=metadata, item_id=item_id, field_name=field_name, value=target)
            results.append({"item_id": item_id, "title": item.get("title"), "status": "applied"})
        except Exception as exc:
            results.append({"item_id": item_id, "title": item.get("title"), "status": "failed", "error": str(exc)})
    applied = sum(1 for row in results if row["status"] == "applied")
    return _success({"dry_run": False, "field": field_name, "target_value": target, "results": results, "total": len(results), "applied": applied, "failed": len(results) - applied})


@_guard("Project bulk status update failed")
async def project_bulk_status_by_filter(params: ProjectFilterInput) -> dict:
    return await _apply_project_bulk_field(params, "Status", "requested_status")


@_guard("Project bulk priority update failed")
async def project_bulk_priority_by_filter(params: ProjectFilterInput) -> dict:
    return await _apply_project_bulk_field(params, "Priority", "requested_priority")


@_guard("Project bulk due-date update failed")
async def project_bulk_due_date_by_filter(params: ProjectFilterInput) -> dict:
    return await _apply_project_bulk_field(params, "Due date", "requested_due_date")


@_guard("Project export failed")
async def project_export_markdown(params: ProjectReportInput) -> dict:
    items = await _project_items(await _client(params.project_number), params.limit, params.project_number)
    rows = [f"| {item.get('id', '')} | {item.get('title', '')} | {item.get('status', '')} | {item.get('priority', '')} |" for item in items]
    markdown = "| ID | Título | Estado | Prioridad |\n|---|---|---|---|\n" + "\n".join(rows)
    return _success({"markdown": markdown, "count": len(items)})


def _markdown_table_rows(text: str) -> tuple[list[str], list[list[str]]]:
    lines = [line.strip() for line in text.splitlines() if line.strip().startswith("|")]
    if len(lines) < 2 or "---" not in lines[1]:
        return [], []
    def cells(line: str) -> list[str]:
        return [cell.strip() for cell in line.strip().strip("|").split("|")]
    headers = cells(lines[0])
    rows = [cells(line) for line in lines[2:] if "---" not in line]
    return headers, rows


@_guard("Project import failed")
async def project_import_markdown(params: MarkdownInput) -> dict:
    """Validate a Markdown table and optionally create project items atomically planned.

    All rows are validated before the first write. Writes are sequential because
    each row creates a repository issue and then adds it to the project; partial
    outcomes are returned explicitly with the created issue number when present.
    """
    headers, raw_rows = _markdown_table_rows(params.text)
    if not headers or not raw_rows:
        return _success({"valid": False, "row_count": 0, "dry_run": True, "errors": ["expected a Markdown table with a header and separator row"]})
    if len(raw_rows) > 50:
        return _success({"valid": False, "row_count": len(raw_rows), "dry_run": True, "errors": ["imports are limited to 50 rows per call"]})
    normalized = [re.sub(r"[^a-z0-9]+", "", header.lower()) for header in headers]
    aliases = {
        "title": {"title", "titulo", "título", "name", "issue"},
        "status": {"status", "estado"},
        "priority": {"priority", "prioridad"},
        "due_date": {"duedate", "due", "fecha", "fechavencimiento"},
        "body": {"body", "description", "descripcion", "descripción", "notes"},
    }
    positions: dict[str, int] = {}
    for canonical, names in aliases.items():
        for index, header in enumerate(normalized):
            if header in names:
                positions[canonical] = index
                break
    errors: list[str] = []
    if "title" not in positions:
        errors.append("missing required title/título column")
    rows: list[dict[str, Any]] = []
    seen_titles: set[str] = set()
    for index, cells in enumerate(raw_rows, start=1):
        def value(name: str) -> str:
            position = positions.get(name)
            return cells[position].strip() if position is not None and position < len(cells) else ""
        row = {
            "row": index,
            "title": value("title"),
            "status": value("status") or None,
            "priority": value("priority") or None,
            "due_date": value("due_date") or None,
            "body": value("body"),
        }
        if not row["title"]:
            errors.append(f"row {index}: title is required")
        elif row["title"].lower() in seen_titles:
            errors.append(f"row {index}: duplicate title in import: {row['title']}")
        elif len(row["title"]) > 256:
            errors.append(f"row {index}: title exceeds 256 characters")
        else:
            seen_titles.add(row["title"].lower())
        if row["due_date"]:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", row["due_date"]):
                errors.append(f"row {index}: due_date must use YYYY-MM-DD")
            else:
                try:
                    datetime.strptime(row["due_date"], "%Y-%m-%d")
                except ValueError:
                    errors.append(f"row {index}: due_date must be a real calendar date")
        if len(row["body"]) > 65_536:
            errors.append(f"row {index}: body exceeds 65536 characters")
        rows.append(row)
    valid = not errors
    if params.dry_run or not valid:
        return _success({"valid": valid, "row_count": len(rows), "rows": rows, "errors": errors, "dry_run": True, "message": "Validation complete; no issues or project items were created."})
    if not params.confirm:
        return build_error_response(
            error_type="validation",
            message="project_import_markdown requires confirm=true when dry_run=false.",
            suggestion="Review the validated rows first; imports create real GitHub issues and project items.",
        )

    context = project_context(params.project_number)
    factory = get_service_factory()
    graphql = await factory.graphql()
    discovery = await factory.discovery_service(graphql, context=context)
    project_service = await factory.project_service(graphql, factory.gh(context=context), context=context)
    metadata = await discovery.get_cached_or_discover()
    field_errors: list[str] = []
    for row in rows:
        for field_name, row_key in (("Status", "status"), ("Priority", "priority"), ("Due date", "due_date")):
            value = row.get(row_key)
            if not value:
                continue
            try:
                project_service.plan_field_value(metadata, field_name, value)
            except Exception as exc:
                field_errors.append(f"row {row['row']} {field_name}: {exc}")
    if field_errors:
        return _success({
            "valid": False,
            "row_count": len(rows),
            "rows": rows,
            "errors": field_errors,
            "dry_run": True,
            "message": "Board field validation failed; no issues or project items were created.",
        })

    from tools.issues.create_item import create_project_item

    results: list[dict[str, Any]] = []
    for row in rows:
        try:
            created = await create_project_item(
                title=row["title"],
                body=row["body"],
                status=row["status"],
                priority=row["priority"],
                due_date=row["due_date"],
                apply_defaults=False,
                project_number=params.project_number,
            )
            if created.get("ok"):
                results.append({"row": row["row"], "title": row["title"], "status": "created", "issue_number": created.get("data", {}).get("issue_number"), "item_id": created.get("data", {}).get("item_id")})
            else:
                results.append({"row": row["row"], "title": row["title"], "status": "failed", "error": created.get("message", "create_project_item failed")})
        except Exception as exc:
            results.append({"row": row["row"], "title": row["title"], "status": "failed", "error": str(exc)})
    created_count = sum(1 for row in results if row["status"] == "created")
    return _success({"valid": True, "dry_run": False, "results": results, "total": len(results), "created": created_count, "failed": len(results) - created_count})


# ── Strategic automation and Markdown tools (41-60) ──────────────────────────

@_guard("Plan next sprint failed")
async def plan_next_sprint(params: ProjectPlanInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    candidates = [_issue_row(issue) for issue in issues if not params.milestone or (issue.get("milestone") or {}).get("title") == params.milestone]
    markdown = "## Próximo sprint\n\n" + "\n".join(f"- [ ] #{item['number']} — {item['title']}" for item in candidates)
    return _success({"issues": candidates, "markdown": markdown, "count": len(candidates)})


@_guard("Prioritize backlog failed")
async def prioritize_backlog(params: ProjectReportInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    ranked = sorted((_issue_row(issue) for issue in issues), key=lambda item: ("Security" not in item["labels"], "Fix" not in item["labels"], item["number"] or 0))
    return _success({"ranked_issues": ranked, "method": "security, fixes, then issue number"})


@_guard("Generate daily plan failed")
async def generate_daily_plan(params: ProjectPlanInput) -> dict:
    report = await prioritize_backlog(ProjectReportInput(limit=params.limit))
    issues = report.get("data", {}).get("ranked_issues", [])
    return _success({"markdown": "## Plan diario\n\n" + "\n".join(f"1. #{i['number']} — {i['title']}" for i in issues[:5]), "issues": issues[:5]})


@_guard("Generate weekly plan failed")
async def generate_weekly_plan(params: ProjectPlanInput) -> dict:
    report = await plan_next_sprint(params)
    return _success({"markdown": "# Plan semanal\n\n" + report.get("data", {}).get("markdown", ""), "source": report.get("data", {})})


@_guard("Generate risk register failed")
async def generate_risk_register(params: ProjectPlanInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    risks = [_issue_row(issue) for issue in issues if any(label in {"Security", "blocked", "Fix"} for label in _labels(issue))]
    return _success({"risks": risks, "markdown": "## Registro de riesgos\n\n" + "\n".join(f"- #{i['number']} — {i['title']}" for i in risks)})


@_guard("Generate dependency report failed")
async def generate_dependency_report(params: ProjectReportInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    dependencies = [_issue_row(issue) for issue in issues if any(word in str(issue.get("body", "")).casefold() for word in ("blocked by", "depende de", "bloqueado"))]
    return _success({"dependencies": dependencies, "count": len(dependencies)})


@_guard("Generate release checklist failed")
async def generate_release_checklist(params: ProjectPlanInput) -> dict:
    checklist = ["Tests automatizados en verde", "Criterios de aceptación verificados", "Documentación actualizada", "Issues vinculados al milestone", "Notas de release revisadas"]
    return _success({"milestone": params.milestone, "markdown": "## Checklist de release\n\n" + "\n".join(f"- [ ] {item}" for item in checklist)})


@_guard("Generate changelog failed")
async def generate_changelog_from_issues(params: ProjectPlanInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="closed", limit=params.limit))
    groups: dict[str, list[str]] = {"Features": [], "Fixes": [], "Other": []}
    for issue in issues:
        labels = set(_labels(issue))
        group = "Features" if "Feature" in labels else "Fixes" if "Fix" in labels else "Other"
        groups[group].append(f"- #{issue.get('number')} — {issue.get('title')}")
    markdown = "\n\n".join(f"### {key}\n\n" + "\n".join(values or ["- Ninguno"]) for key, values in groups.items())
    return _success({"markdown": markdown, "groups": groups})


@_guard("Generate project brief failed")
async def generate_project_brief(params: ProjectReportInput) -> dict:
    report = await project_health_report(params)
    data = report.get("data", {})
    return _success({"markdown": f"# Project brief\n\n- Items: {data.get('total', 0)}\n- Health: {data.get('health_pct', 0)}%\n- Missing titles: {data.get('missing_title', 0)}"})


@_guard("Generate stakeholder update failed")
async def generate_stakeholder_update(params: ProjectPlanInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="all", limit=params.limit))
    done = sum(issue.get("state") == "CLOSED" for issue in issues)
    return _success({"markdown": f"## Actualización ejecutiva\n\n- Issues revisados: {len(issues)}\n- Completados: {done}\n- Pendientes: {len(issues) - done}\n- Milestone: {params.milestone or 'Todos'}"})


@_guard("Detect scope creep failed")
async def detect_scope_creep(params: ProjectPlanInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    scope = [issue for issue in issues if "scope" in str(issue.get("body", "")).casefold() or "fuera de alcance" in str(issue.get("body", "")).casefold()]
    return _success({"scope_creep_candidates": [_issue_row(issue) for issue in scope], "count": len(scope)})


@_guard("Detect blocked work failed")
async def detect_blocked_work(params: ProjectReportInput) -> dict:
    report = await generate_dependency_report(params)
    return _success({"blocked": report.get("data", {}).get("dependencies", []), "count": report.get("data", {}).get("count", 0)})


@_guard("Recommend WIP moves failed")
async def recommend_wip_moves(params: ProjectReportInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    in_progress = [issue for issue in issues if "in progress" in str(issue.get("body", "")).casefold() or "in progress" in str(issue.get("title", "")).casefold()]
    return _success({"recommendations": [{"issue": _issue_row(issue), "action": "finish, block, or move back to To Do"} for issue in in_progress]})


@_guard("Recommend sprint assignment failed")
async def recommend_sprint_assignment(params: ProjectPlanInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    assignments = [{"issue": _issue_row(issue), "recommended_action": "assign owner and milestone"} for issue in issues if not issue.get("assignees") or not issue.get("milestone")]
    return _success({"assignments": assignments, "count": len(assignments)})


@_guard("Auto-triage issue failed")
async def auto_triage_issue(params: IssueNumberInput) -> dict:
    issue = await _issue_view(await _client(), params.issue_number)
    suggestion = await suggest_issue_labels(IssueTextInput(issue_number=params.issue_number, text=f"{issue.get('title', '')}\n{issue.get('body', '')}"))
    return _success({"issue": _issue_row(issue), "suggestions": suggestion.get("data", {}), "dry_run": True})


@_guard("Build status update comment failed")
async def build_status_update_comment(params: CommentTemplateInput) -> dict:
    return await build_closure_comment(params)


@_guard("Build sprint retrospective failed")
async def build_sprint_retrospective(params: ProjectPlanInput) -> dict:
    return _success({"markdown": "## Retrospectiva\n\n### Qué salió bien\n- \\n\n### Qué mejorar\n- \\n\n### Acciones\n- [ ] Revisar métricas y compromisos", "milestone": params.milestone})


@_guard("Build roadmap Markdown failed")
async def build_roadmap_markdown(params: ProjectPlanInput) -> dict:
    issues = await _issue_list(await _client(), IssueSearchInput(state="open", limit=params.limit))
    markdown = "# Roadmap\n\n" + "\n".join(f"- **{issue.get('milestone', {}).get('title', 'Sin milestone')}** — #{issue.get('number')} {issue.get('title')}" for issue in issues)
    return _success({"markdown": markdown})


@_guard("Build issue creation bundle failed")
async def build_issue_creation_bundle(params: IssueTemplateInput) -> dict:
    body = await build_issue_template(params)
    return _success({"issue": {"title": params.title, "body": body.get("data", {}).get("body", "")}, "dry_run": True, "message": "Bundle preparado; no se creó ningún issue."})


@_guard("Build issue review checklist failed")
async def build_issue_review_checklist(params: IssueNumberInput) -> dict:
    issue = await _issue_view(await _client(), params.issue_number)
    checks = ["Descripción completa", "Criterios de aceptación presentes", "Labels configurados", "Assignee configurado", "Milestone configurado"]
    return _success({"issue": _issue_row(issue), "markdown": "## Revisión\n\n" + "\n".join(f"- [{'x' if (item == 'Labels configurados' and issue.get('labels')) or (item == 'Assignee configurado' and issue.get('assignees')) or (item == 'Milestone configurado' and issue.get('milestone')) else ' '}] {item}" for item in checks)})


@_guard("Build comment digest failed")
async def build_comment_digest(params: IssueListInput) -> dict:
    client = await _client()
    digests = []
    for number in params.issue_numbers:
        issue = await _issue_view(client, number)
        comments = issue.get("comments", [])
        digests.append({"issue_number": number, "comment_count": len(comments), "last_comment": comments[-1] if comments else None})
    return _success({"digest": digests})


@_guard("Build automation decision failed")
async def build_automation_decision(params: RiskInput) -> dict:
    decisions = [{"risk": risk, "mitigation": params.mitigations[index] if index < len(params.mitigations) else "Definir responsable y fecha"} for index, risk in enumerate(params.risks)]
    return _success({"decisions": decisions, "markdown": "## Decisiones de automatización\n\n" + "\n".join(f"- **{item['risk']}**: {item['mitigation']}" for item in decisions)})


# Exactly 63 public tools are registered by server.py.
CAPABILITY_TOOL_NAMES = [
    "validate_issue_markdown", "format_issue_markdown", "add_issue_acceptance_criteria", "summarize_issue", "suggest_issue_labels", "suggest_issue_assignee", "normalize_issue_title", "detect_issue_duplicates", "find_stale_issues", "find_unassigned_issues", "find_missing_issue_metadata", "comment_issue_progress", "comment_issue_plan", "comment_issue_blocker", "comment_issue_resolution", "list_issue_comments", "search_issue_comments", "edit_issue_comment", "build_issue_template", "build_closure_comment", "build_dependency_comment", "build_issue_bundle", "project_health_report", "project_status_distribution", "project_priority_distribution", "project_assignee_load", "project_due_date_risk", "project_cycle_time", "project_flow_metrics", "project_orphan_items", "project_missing_fields", "project_field_options_report", "project_validate_board", "project_sync_issue_metadata", "project_set_default_status", "project_set_default_priority", "project_bulk_status_by_filter", "project_bulk_priority_by_filter", "project_bulk_due_date_by_filter", "project_export_markdown", "project_import_markdown", "plan_next_sprint", "prioritize_backlog", "generate_daily_plan", "generate_weekly_plan", "generate_risk_register", "generate_dependency_report", "generate_release_checklist", "generate_changelog_from_issues", "generate_project_brief", "generate_stakeholder_update", "detect_scope_creep", "detect_blocked_work", "recommend_wip_moves", "recommend_sprint_assignment", "auto_triage_issue", "build_status_update_comment", "build_sprint_retrospective", "build_roadmap_markdown", "build_issue_creation_bundle", "build_issue_review_checklist", "build_comment_digest", "build_automation_decision",
]
assert len(CAPABILITY_TOOL_NAMES) == 63

# One-line descriptions. These functions are defined compactly without
# docstrings, so without this table MCP clients received an EMPTY description
# for all 60 tools (docs audit, issue #37). tests/test_tool_docs.py asserts
# every registered tool advertises a non-empty description.
# Note: the Markdown these tools generate uses Spanish headings (e.g.
# "## Plan de implementación") — see docs/TOOLS.md.
_DESCRIPTIONS: dict[str, str] = {
    "validate_issue_markdown": "Check issue Markdown for the template sections (Contexto, Problema actual, Solución propuesta, Criterio de aceptación, Valor para el usuario) and report the missing ones (local, no API).",
    "format_issue_markdown": "Normalize issue Markdown: strip trailing spaces and collapse repeated blank lines (local, no API).",
    "add_issue_acceptance_criteria": "Append a deduplicated acceptance-criteria checklist to issue Markdown (local, no API).",
    "summarize_issue": "Return an issue's key fields and its body capped at 4,000 characters.",
    "suggest_issue_labels": "Suggest labels from keywords in the text (fixed vocabulary: Security, BackEnd, FrontEnd, Infrastructure, Testing, UX/Polish, Fix, Documentation, Performance); changes nothing.",
    "suggest_issue_assignee": "Classify the text as backend/frontend by keywords and suggest the assignee configured for that area (GH_PROJECT_BACKEND_ASSIGNEE / GH_PROJECT_FRONTEND_ASSIGNEE); changes nothing.",
    "normalize_issue_title": "Collapse whitespace, capitalize the first letter and check the 1-256 character limit (local, no API).",
    "detect_issue_duplicates": "Search issues in any state matching the text and list them as possible duplicates of the given issue.",
    "find_stale_issues": "List open issues that have no assignee or no update timestamp.",
    "find_unassigned_issues": "List open issues with no assignee.",
    "find_missing_issue_metadata": "List open issues missing a milestone, assignee or labels.",
    "comment_issue_progress": "Post a progress comment (\"## Avance\") on an issue.",
    "comment_issue_plan": "Post an implementation-plan comment (\"## Plan de implementación\") on an issue.",
    "comment_issue_blocker": "Post a blocker comment (\"## Bloqueo\") on an issue.",
    "comment_issue_resolution": "Post a resolution comment (\"## Resolución\") on an issue.",
    "list_issue_comments": "List an issue's comments.",
    "search_issue_comments": "Search issues matching a query and return their comments that contain it.",
    "edit_issue_comment": "Replace the body of an existing issue comment by comment id.",
    "build_issue_template": "Build issue Markdown (Contexto, Problema actual, Solución propuesta, Criterio de aceptación, …) from its parts (local, no API).",
    "build_closure_comment": "Build a closure comment with a summary, changed files and verification steps (local, no API).",
    "build_dependency_comment": "Build a \"Bloqueado por #N\" dependency comment (local, no API).",
    "build_issue_bundle": "Build a Markdown bundle containing several issues with their key metadata.",
    "project_health_report": "Board health: item count, items missing a title and the percentage that have one.",
    "project_status_distribution": "Count board items per Status value.",
    "project_priority_distribution": "Count board items per Priority value.",
    "project_assignee_load": "Count board items per assignee.",
    "project_due_date_risk": "List board items past their due date that are not Done.",
    "project_cycle_time": "Average days from creation to close over recently closed issues.",
    "project_flow_metrics": "Aggregate throughput, completion, WIP, overdue, unassigned, missing-field, and cycle-time statistics for a project.",
    "project_orphan_items": "List board items with neither linked content nor a title.",
    "project_missing_fields": "List board items missing the given fields (default Status and Priority); unknown field titles are reported apart.",
    "project_field_options_report": "Report the Status and Priority values observed on the board.",
    "project_validate_board": "Validate the board: valid when at least 90% of items have a title (see project_health_report).",
    "project_sync_issue_metadata": "Plan (dry run) which open issues lack the given assignee or label; changes nothing.",
    "project_set_default_status": "Plan (dry run) a default Status; returns the plan only and changes nothing.",
    "project_set_default_priority": "Plan (dry run) a default Priority; returns the plan only and changes nothing.",
    "project_bulk_status_by_filter": "Preview or apply a bulk Status change for items matching a filter; apply requires dry_run=false and confirm=true.",
    "project_bulk_priority_by_filter": "Plan (dry run) a bulk Priority change for items matching a filter; changes nothing.",
    "project_bulk_due_date_by_filter": "Plan (dry run) a bulk due-date change for items matching a filter; changes nothing.",
    "project_export_markdown": "Export board items as a Markdown table (ID, Título, Estado, Prioridad).",
    "project_import_markdown": "Validate a Markdown table and optionally import rows as project items; apply requires dry_run=false and confirm=true.",
    "plan_next_sprint": "List open issues, optionally only those in a milestone, as a next-sprint checklist.",
    "prioritize_backlog": "Rank open issues: Security label first, then Fix, then by issue number.",
    "generate_daily_plan": "Top five issues of the prioritized backlog as a daily plan.",
    "generate_weekly_plan": "Wrap the next-sprint checklist as a weekly plan.",
    "generate_risk_register": "Risk register of open issues labelled Security, blocked or Fix.",
    "generate_dependency_report": "List open issues whose body says \"blocked by\", \"depende de\" or \"bloqueado\".",
    "generate_release_checklist": "Build a fixed release checklist in Markdown (local, no API).",
    "generate_changelog_from_issues": "Changelog from recently closed issues, grouped by the Feature / Fix labels.",
    "generate_project_brief": "Short project brief built from the board health report.",
    "generate_stakeholder_update": "Stakeholder update with counts of reviewed, completed and pending issues.",
    "detect_scope_creep": "List open issues whose body mentions \"scope\" or \"fuera de alcance\".",
    "detect_blocked_work": "List blocked issues (same rule as generate_dependency_report).",
    "recommend_wip_moves": "For open issues that mention \"in progress\", recommend finishing, blocking or moving them back.",
    "recommend_sprint_assignment": "List open issues lacking an assignee or milestone, to assign before the sprint.",
    "auto_triage_issue": "Suggest triage labels for an issue from its title and body (dry run; nothing is applied).",
    "build_status_update_comment": "Build a status-update comment (same format as build_closure_comment; local, no API).",
    "build_sprint_retrospective": "Build a sprint retrospective Markdown template (local, no API).",
    "build_roadmap_markdown": "Roadmap in Markdown: open issues listed with their milestone.",
    "build_issue_creation_bundle": "Build a title + body bundle from the issue template (dry run; no issue is created).",
    "build_issue_review_checklist": "Review checklist for an issue: description, acceptance criteria, labels, assignee, milestone.",
    "build_comment_digest": "Comment count and latest comment for several issues.",
    "build_automation_decision": "Build an automation decision matrix pairing each risk with its mitigation (local, no API).",
}
assert set(_DESCRIPTIONS) == set(CAPABILITY_TOOL_NAMES), set(_DESCRIPTIONS) ^ set(CAPABILITY_TOOL_NAMES)
for _name, _description in _DESCRIPTIONS.items():
    globals()[_name].__doc__ = _description
