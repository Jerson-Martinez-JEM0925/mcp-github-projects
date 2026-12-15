# Changelog

All notable changes to the GitHub Project Management MCP Server will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### 🐛 Bug Fixes

- **Return the numeric `comment_id` from list_issue_comments and search_issue_comments**, so their output can be passed to edit_issue_comment.

## [1.12.3] - 2026-12-14

### 🐛 Bug Fixes

- **Let project_missing_fields check any field title** by @Jerson-Martinez-JEM0925 in [#223](https://github.com/jersonmartinez/mcp-github-projects/pull/223).

### 📦 Release data

- **Version:** `v1.12.3` (`patch` bump from `v1.12.2` — corrected behavior).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#223](https://github.com/jersonmartinez/mcp-github-projects/pull/223); merge commit `289e219cefd7`.
- **Compare:** [`v1.12.2...v1.12.3`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.12.2...v1.12.3).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.12.3` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.12` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.12.3`.

## [1.12.2] - 2026-12-09

### 📚 Documentation

- **Redesign the GitHub Pages site** by @Jerson-Martinez-JEM0925 in [#222](https://github.com/jersonmartinez/mcp-github-projects/pull/222).

### 📦 Release data

- **Version:** `v1.12.2` (`patch` bump from `v1.12.1` — documentation update).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#222](https://github.com/jersonmartinez/mcp-github-projects/pull/222); merge commit `1184cc62f905`.
- **Compare:** [`v1.12.1...v1.12.2`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.12.1...v1.12.2).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.12.2` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.12` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.12.2`.

## [1.12.1] - 2026-12-09

### 📚 Documentation

- **Add bilingual docs, Pages site, registry manifest and release guidance** by @Jerson-Martinez-JEM0925 in [#221](https://github.com/jersonmartinez/mcp-github-projects/pull/221).

### Added

- Static GitHub Pages site in English and Spanish (`site/`) with self-contained SVG architecture, permission and plan/apply diagrams, and a validation script (`scripts/check_site.py`).
- `pages.yaml` workflow: validates the site and registry manifest on pull requests and deploys from `main` only when the owner sets `PAGES_ENABLED=true`.
- `server.json` MCP Registry manifest and the `io.modelcontextprotocol.server.name` image label.
- `README.es.md` and new guides: `docs/LLM_GUIDE.md`, `docs/DEVOPS_WORKFLOWS.md`, `docs/DEPLOYMENT.md`, `docs/RELEASE_VERIFICATION.md`, `docs/PAGES_AND_REGISTRY.md`.

### 📦 Release data

- **Version:** `v1.12.1` (`patch` bump from `v1.12.0` — documentation update).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#221](https://github.com/jersonmartinez/mcp-github-projects/pull/221); merge commit `8df2bf3705cc`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.12.0...v1.12.1`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.12.0...v1.12.1).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.12.1` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.12` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.12.1`.

## [1.12.0] - 2026-12-09

### 🚀 Features

- **Harden redaction, destructive hints, dry_run and board-free issue creation** by @Jerson-Martinez-JEM0925 in [#220](https://github.com/jersonmartinez/mcp-github-projects/pull/220).

### 📦 Release data

- **Version:** `v1.12.0` (`minor` bump from `v1.11.4` — new user-facing capability).
- **Compatibility:** ✅ backwards-compatible feature release.
- **Source:** pull request [#220](https://github.com/jersonmartinez/mcp-github-projects/pull/220); merge commit `19cc8fe58633`.
- **Compare:** [`v1.11.4...v1.12.0`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.11.4...v1.12.0).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.12.0` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.12` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.12.0`.

## [1.11.4] - 2026-12-03

### 🐛 Bug Fixes

- **Require branch context for slashed prefixes in agent guidance** by @Jerson-Martinez-JEM0925 in [#208](https://github.com/jersonmartinez/mcp-github-projects/pull/208).

### Fixed

- Inferred branch prefixes no longer treat folder names in agent guidance (for example `` `docs/` `` in a sentence about documentation) as branch types. Slashed tokens now need branch-naming context, like bare and pipe-separated tokens, so a folder mention cannot intersect a CI validator down to a single prefix and block every other branch.
- Branch-naming context is matched on whole words in English and Spanish (`branch`/`rama`, `prefix`/`prefijo`, `naming`/`nomenclatura`/`convención`), so `programa` no longer counts as `rama`.
- Workflow validators that escape the slash (`^(feat|fix)\/...`) are now parsed, so their prefixes take part in the policy instead of being ignored.

### 📦 Release data

- **Version:** `v1.11.4` (`patch` bump from `v1.11.3` — corrected behavior).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#208](https://github.com/jersonmartinez/mcp-github-projects/pull/208); merge commit `a1e6608a5e46`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.11.3...v1.11.4`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.11.3...v1.11.4).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.11.4` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.11` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.11.4`.

## [1.11.3] - 2026-12-02

### 🐛 Bug Fixes

- **Parse pipe-delimited branch prefixes from AGENTS.md** by @jersonmartinez in [#206](https://github.com/jersonmartinez/mcp-github-projects/pull/206).

### Fixed

- Parse pipe-separated branch-type lists in agent guidance so documentation/workflow policy intersections do not omit valid types such as `feat/`.

### 📦 Release data

- **Version:** `v1.11.3` (`patch` bump from `v1.11.2` — corrected behavior).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#206](https://github.com/jersonmartinez/mcp-github-projects/pull/206); merge commit `d181fdf15f90`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.11.2...v1.11.3`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.11.2...v1.11.3).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.11.3` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.11` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.11.3`.

## [1.11.2] - 2026-12-02

### 🐛 Bug Fixes

- **Make branch policy repository-driven by default** by @jersonmartinez in [#204](https://github.com/jersonmartinez/mcp-github-projects/pull/204).

### Fixed

- Remove the `chatbot/` default branch fence. An unset MCP prefix allowlist no longer restricts branch prefixes globally; discovered repository prefixes and complete workflow naming regexes are enforced consistently across branch creation, commits, pull requests, and preflight validation.

### 📦 Release data

- **Version:** `v1.11.2` (`patch` bump from `v1.11.1` — corrected behavior).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#204](https://github.com/jersonmartinez/mcp-github-projects/pull/204); merge commit `32299391c2a0`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.11.1...v1.11.2`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.11.1...v1.11.2).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.11.2` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.11` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.11.2`.

## [1.11.1] - 2026-12-02

### ⚡ Performance

- **Implement audit-driven optimization** by @jersonmartinez in [#201](https://github.com/jersonmartinez/mcp-github-projects/pull/201).

### 📦 Release data

- **Version:** `v1.11.1` (`patch` bump from `v1.11.0` — performance improvement).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#201](https://github.com/jersonmartinez/mcp-github-projects/pull/201); merge commit `6bc5c785497e`.
- **Compare:** [`v1.11.0...v1.11.1`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.11.0...v1.11.1).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.11.1` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.11` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.11.1`.

## [1.11.0] - 2026-12-02

### 🚀 Features

- **Add secure agent publication control plane** by @jersonmartinez in [#202](https://github.com/jersonmartinez/mcp-github-projects/pull/202).

### 🚀 Features

- Add a secure agent publishing control plane: `get_runtime_config`, `reload_config`, `diagnose_setup`, `get_capabilities`, `validate_publish_plan`, `preview_patch`, `commit_patch`, and `recover_publish_operation`.
- Support hot reload for safe call-time configuration keys while reporting environment-shadowed and restart-required keys explicitly.
- Enforce pre-write publication validation against MCP write fences and optional repository `.github/agent-policy.yaml` policies, including branch-prefix intersections, workflow-validator inference, protected paths, commit grouping, overwrite risk, and token-reported write permission.
- Add optimistic patch publication with deterministic multi-commit grouping, idempotent operation IDs, persistent recovery metadata, hash-based reconciliation, and explicit resume.
- Add configurable protected-path governance for `.github/workflows/**` with explicit protected/dangerous confirmations and metadata-only audit records.
- Accept `MCP_ACCESS_LEVEL=dangerous_write` as a least-privilege level for confirmation-gated protected publishing without exposing permanent-delete tools.
- Add `server.read` and `server.write` capabilities for runtime inspection and controlled configuration reload.
- Reuse an existing branch or open pull request after explicit read-only reconciliation when creation fails because it already exists; no create mutation is blindly retried, and an existing PR title/body is not silently overwritten.

### ⚠️ Breaking changes

- No API/schema breaking changes. Existing tools and environment variables remain supported. Runtime validation is intentionally stricter in one security case: `create_branch` and `create_pull_request` now refuse branch names rejected by an explicit repository `.github/agent-policy.yaml` (or the intersection of clearly documented conventions and workflow branch-name validators when no machine-readable policy exists) before creating the branch or pull request. The PR-create reuse behavior changes a validation failure into a successful reconciliation response only when a matching open PR is found.

### 📚 Documentation

- Document the secure publishing architecture, repository agent-policy schema, configuration, recovery protocol, troubleshooting, and structured error examples in `docs/SECURE_PUBLISHING.md`.

### 📦 Release data

- **Version:** `v1.11.0` (`minor` bump from `v1.10.1` — new user-facing capability).
- **Compatibility:** ✅ backwards-compatible feature release.
- **Source:** pull request [#202](https://github.com/jersonmartinez/mcp-github-projects/pull/202); merge commit `5138adb10188`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.10.1...v1.11.0`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.10.1...v1.11.0).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.11.0` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.11` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.11.0`.

## [1.10.1] - 2026-12-01

### 🐛 Bug Fixes

- **Repair GitHub config path allowlist syntax** by @jersonmartinez in [#193](https://github.com/jersonmartinez/mcp-github-projects/pull/193).

### 📦 Release data

- **Version:** `v1.10.1` (`patch` bump from `v1.10.0` — corrected behavior).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#193](https://github.com/jersonmartinez/mcp-github-projects/pull/193); merge commit `2a8bf9091701`.
- **Compare:** [`v1.10.0...v1.10.1`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.10.0...v1.10.1).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.10.1` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.10` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.10.1`.

## [1.10.0] - 2026-12-01

### 🚀 Features

- **Allow exact non-workflow .github config paths** by @jersonmartinez in [#191](https://github.com/jersonmartinez/mcp-github-projects/pull/191).

### 📦 Release data

- **Version:** `v1.10.0` (`minor` bump from `v1.9.0` — new user-facing capability).
- **Compatibility:** ✅ backwards-compatible feature release.
- **Source:** pull request [#191](https://github.com/jersonmartinez/mcp-github-projects/pull/191); merge commit `cc87732a1cae`.
- **Compare:** [`v1.9.0...v1.10.0`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.9.0...v1.10.0).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.10.0` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.10` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.10.0`.

## [1.9.0] - 2026-12-01

### 🚀 Features

- **Add safe configuration placeholders** by @jersonmartinez in [#189](https://github.com/jersonmartinez/mcp-github-projects/pull/189).

### Changed

- Rebaselined the stable MCP tool-schema digest for the repository Actions
  configuration placeholders. Their descriptions now document exact-name
  preservation and GitHub's non-atomic secret upsert limitation; parameter and
  output shapes are unchanged.

### 📦 Release data

- **Version:** `v1.9.0` (`minor` bump from `v1.8.0` — new user-facing capability).
- **Compatibility:** ✅ backwards-compatible feature release.
- **Source:** pull request [#189](https://github.com/jersonmartinez/mcp-github-projects/pull/189); merge commit `cba89f2a2e38`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.8.0...v1.9.0`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.8.0...v1.9.0).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.9.0` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.9` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.9.0`.

## [1.8.0] - 2026-11-28

### 🚀 Features

- **Expose governed write policy** by @jersonmartinez in [#179](https://github.com/jersonmartinez/mcp-github-projects/pull/179).

### Added

- `server_info` now reports the effective governed-commit branch and path
  fences, including the exact workflow-file allowlist, without exposing
  credentials or changing authorization policy.

### 📦 Release data

- **Version:** `v1.8.0` (`minor` bump from `v1.7.0` — new user-facing capability).
- **Compatibility:** ✅ backwards-compatible feature release.
- **Source:** pull request [#179](https://github.com/jersonmartinez/mcp-github-projects/pull/179); merge commit `a2702bf67ca2`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.7.0...v1.8.0`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.7.0...v1.8.0).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.8.0` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.8` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.8.0`.

## [1.7.0] - 2026-11-26

### 🚀 Features

- **Add safe workflow automation and lifecycle control** by @jersonmartinez in [#177](https://github.com/jersonmartinez/mcp-github-projects/pull/177).

### Added

- Safe execution upgrades for project automation: `validate_project_field_values`,
  executable dry-run-first bulk-by-filter operations, Markdown table imports with
  all-row validation, native Projects V2 workflow visibility, workflow deletion
  guarded as a permanent-delete operation, and aggregated project flow metrics.
- Guided MCP prompts for pull-request review, release readiness, issue triage,
  sprint closeout, and project health reviews. Prompts orchestrate tools without
  bypassing access levels, profiles, scope lock, dry-run, or confirmation gates.
- Release and deployment lifecycle tools: update releases, list/upload/delete
  release assets, and create deployment statuses. Release-asset deletion verifies
  release ownership and requires full access plus explicit confirmation.

### Changed

- `bulk_update_items` now defaults to a validated dry-run plan and revalidates all
  field values before applying any write, preventing invalid friendly values from
  starting a partially planned mutation.
- The generated tool catalog now covers 188 tools, including explicit MCP
  read/write/destructive annotations for client-side safety UX.

### 📦 Release data

- **Version:** `v1.7.0` (`minor` bump from `v1.6.2` — new user-facing capability).
- **Compatibility:** ✅ backwards-compatible feature release.
- **Source:** pull request [#177](https://github.com/jersonmartinez/mcp-github-projects/pull/177); merge commit `c9f5e58ffc91`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.6.2...v1.7.0`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.6.2...v1.7.0).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.7.0` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.7` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.7.0`.

## [1.6.2] - 2026-11-26

### 🐛 Bug Fixes

- **Resolve items by number beyond GH_PROJECT_MAX_ITEMS** by @Jerson-Martinez-JEM0925 in [#174](https://github.com/jersonmartinez/mcp-github-projects/pull/174).

### 📦 Release data

- **Version:** `v1.6.2` (`patch` bump from `v1.6.1` — corrected behavior).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#174](https://github.com/jersonmartinez/mcp-github-projects/pull/174); merge commit `a7cd678a0131`.
- **Compare:** [`v1.6.1...v1.6.2`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.6.1...v1.6.2).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.6.2` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.6` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.6.2`.

## [1.6.1] - 2026-11-26

### 📚 Documentation

- **Clarify multiline PR body input semantics** by @jersonmartinez in [#175](https://github.com/jersonmartinez/mcp-github-projects/pull/175).

### 📦 Release data

- **Version:** `v1.6.1` (`patch` bump from `v1.6.0` — documentation update).
- **Compatibility:** ✅ backwards-compatible fix or maintenance release.
- **Source:** pull request [#175](https://github.com/jersonmartinez/mcp-github-projects/pull/175); merge commit `527b2c40a3d7`.
- **Compare:** [`v1.6.0...v1.6.1`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.6.0...v1.6.1).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.6.1` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.6` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.6.1`.

## [1.6.0] - 2026-11-26

### 🚀 Features

- **Automate merge-to-main release pipelines** by @jersonmartinez in [#167](https://github.com/jersonmartinez/mcp-github-projects/pull/167).

### Added

- **Multiple Project V2 boards per organization**: `GH_PROJECT_PROJECT_NUMBERS`
  defines an allowlist of boards, while project-board tools accept an optional
  `project_number` selector. The legacy `GH_PROJECT_PROJECT_NUMBER` remains the
  default. Metadata caches and diagnostics are isolated per selected board, and
  the stable MCP tool-schema digest is rebaselined for the additive parameters.

### Fixed

- **`compare_branches` and `create_promotion_pull_request` list the pull
  requests actually included in `base...head`**: they now resolve the merged
  PRs associated with each compared commit (`commits/{sha}/pulls`), deduplicated
  and excluding earlier `head → base` promotions. Before, they listed PRs whose
  head branch was `head`, which in a promotion model are previous promotion PRs,
  so the "included pull requests" table was empty or wrong. A
  `pull_requests_truncated` flag reports when the comparison has more commits
  than were scanned.
- **`get_pull_request_merge_readiness` review decision**: a later `COMMENTED`
  or `PENDING` review no longer overrides a reviewer's approval, and a
  `DISMISSED` review withdraws that reviewer's decision.

### 📦 Release data

- **Version:** `v1.6.0` (`minor` bump from `v1.5.1` — new user-facing capability).
- **Compatibility:** ✅ backwards-compatible feature release.
- **Source:** pull request [#167](https://github.com/jersonmartinez/mcp-github-projects/pull/167); merge commit `7105404053c1`.
- **Scope:** includes curated changes that were accumulated under `[Unreleased]` before automation.
- **Compare:** [`v1.5.1...v1.6.0`](https://github.com/jersonmartinez/mcp-github-projects/compare/v1.5.1...v1.6.0).
- **Container image:** `ghcr.io/jersonmartinez/mcp-github-projects:1.6.0` (also `ghcr.io/jersonmartinez/mcp-github-projects:1.6` and `ghcr.io/jersonmartinez/mcp-github-projects:latest`).
- **Upgrade:** `docker pull ghcr.io/jersonmartinez/mcp-github-projects:1.6.0`.

## [1.5.1] - 2026-11-20

### Added

- **`include_reviews` on `get_pull_request_detail`**: new optional flag
  (default `true`) so callers can fetch core PR metadata without the extra
  `/reviews` call — combined with the existing `include_files` flag a
  cheap core-only detail is now possible for batch enrichment. (#146)

### Changed

- **Resilient `gh` CLI calls**: `GHCLIClient.run` now retries
  `CLITimeoutError` and transient `CLIError`s (rate limit, HTTP 429/5xx,
  connection faults) with `retry_delay_seconds` backoff, up to
  `retry_attempts` extra tries (default raised 1 → 2) — restricted to
  read-only commands so a timed-out mutation is never replayed (the error
  is flagged `retryable: false` instead). Default
  `timeout_seconds` raised 10 → 30 after observing systematic 10-second
  timeouts on `/files` and `/reviews` endpoints of large repos. (#145)

- **Structured transient-error envelopes**: `ToolError` gained optional
  `retryable`, `timeout_seconds`, `upstream`, `endpoint` and `attempts`
  fields, populated for CLI timeouts and transient CLI errors so callers
  can decide to retry programmatically. (#147)

## [1.5.0] - 2026-11-19

### Added

- **Pull request reviews**: added `list_pull_request_reviews` (reviewer,
  verdict, summary body and inline comments, plus `latest_state_by_reviewer`)
  and `review_pull_request` (submit `approve`, `request_changes`, or
  `comment` reviews authored by the authenticated caller), both honoring
  `GH_PROJECT_SCOPE_LOCK` and requiring `pull_requests.read` /
  `pull_requests.write`.

- **Organization-wide repository targeting**: repository-scoped tools now
  accept optional `owner`/`repo` overrides resolved through the new
  `core.access.resolve_repository` helper. With `GH_PROJECT_SCOPE_LOCK=false`
  a single server can operate on any repository the caller's token can reach;
  with the lock on, foreign targets are still refused before any GitHub call.
  Covered tools include PR listing/detail, PR↔issue lifecycle, issue
  create/edit/close/comment/sub-issue operations, labels, milestones,
  repository contents (files, code search, branches, governed commits),
  quality/diagnostic reports, bulk issue operations, release notes, pull
  request create/update/link/bulk-assign, and the permanent-delete tools.
  Project-board tools remain bound to the configured Projects V2 board.
  See `docs/MULTI_SCOPE_CONFIGURATION.md` for the new organization-wide mode.

### Fixed

- **Project item lookup on multi-repository boards**: `update_project_item_fields` (and every tool that resolves an issue/PR number to a board item) matched only the number, so on a Project V2 board shared by several repositories it could update `#81` of another repository instead of the configured one. `resolve_item_id` now matches the configured repository (by the item URL) and, when no repository is configured, refuses numbers that are ambiguous across repositories.

- **`list_sub_issues` pagination**: parents with more than 50 sub-issues were silently truncated to the first 50. The tool now pages through every sub-issue (100 per request, following the GraphQL cursor) and also returns `total_count`.

### Added

- **`update_milestone`**: partially update an existing milestone through the GitHub REST API, including title, description, due date, and state. It supports clearing `due_on`, validates state values, honors `GH_PROJECT_SCOPE_LOCK`, and requires `planning.write`.

- **Issue dependencies**: added `list_issue_dependencies`,
  `add_issue_dependency`, and `remove_issue_dependency`, backed by GitHub's
  REST issue-dependencies endpoints. They return normalized issue summaries,
  resolve REST IDs internally for writes, are idempotent, honor
  `MCP_ACCESS_LEVEL` and `GH_PROJECT_SCOPE_LOCK`, and send an explicit REST API
  version header.

- **Project item field values**: every project item returned by
  `list_project_items` (and any tool built on the same reader) now includes
  `fields`, a map of field display name to value for **all** field values set
  on the item: single-select option name, date (`YYYY-MM-DD`), number, text and
  milestone title. Custom fields such as a phase, a start date or an external
  ticket link were previously dropped because only Status, Priority, Milestone,
  Due date and Estimate had dedicated attributes. Those attributes are
  unchanged.

- **`attach_file_to_issue`**: attach one or more files to an issue (or pull
  request) by committing them, binary-safe, and linking them from a single
  issue comment. GitHub exposes no public API for the issue UI's drag-and-drop
  attachments, so each file (supplied as base64, up to 10 MB each / 25 MB per
  call, max 10 files) is written through the Contents API to a
  configuration-fenced, non-default branch (`GH_PROJECT_WRITE_BRANCH_PREFIXES`,
  default `chatbot/`) under `.attachments/issue-<n>/`, then referenced from an
  issue comment (images embedded, other files listed). Overwriting an existing
  attachment path is handled. Requires `contents.write` + `comments.write`, so
  it is exposed at `MCP_ACCESS_LEVEL=write` and above.

### Changed

- **PR mutation response validation**: `create_pull_request` and `update_pull_request` now reject provider responses missing the PR number or canonical URL instead of returning a misleading success envelope; troubleshooting documents safe reconciliation before retrying.

## [1.4.0] - 2026-10-08

### Added

- **Repository contents tools**: `list_repository_directory` (one level or
  the whole subtree, glob/substring filter, explicit `truncated`),
  `get_repository_file` (UTF-8 text paged by characters, with the file URL)
  and `search_repository_code` (code search pinned to the configured
  repository). Paths with `..`, empty segments or backslashes are refused.
- **Pull request listing**: `list_pull_requests` (open / closed / merged / all,
  author, base and free search terms; `state=merged` is ordered by merge date)
  and `get_pull_request_detail` (description, branches, reviews per user and
  changed files). `search_issues` cannot do this because `gh issue list`
  rejects PR qualifiers.
- **Governed commits**: `create_branch` and `commit_files` (GraphQL
  `createCommitOnBranch`, so commits are attributed to the token owner). Only
  branches matching `GH_PROJECT_WRITE_BRANCH_PREFIXES` (default `chatbot/`),
  never the default branch, never `.github/`, and optionally only
  `GH_PROJECT_WRITE_PATH_PREFIXES`.
- **`MCP_WRITE_TOOL_ALLOWLIST`**: expose only the listed write/delete tools
  (parity with mcp-monday-projects); unknown names fail at startup.
- **Server instructions** in the MCP `initialize` result, replaceable with
  `MCP_SERVER_INSTRUCTIONS` (parity with mcp-monday-projects), so clients such
  as LibreChat steer the model to call tools instead of answering from memory.
- New capabilities `contents.read` / `contents.write`.

### Fixed

- `paginated_issue_page` used the REST issues endpoint, which mixes pull
  requests in: a page of 5 could return 2 issues with `has_more: false` while
  hundreds existed, and `query` was ignored. It now uses search with
  `is:issue`, honours `query`, and reports `total_count` and a correct
  `has_more`.

- `create_project_item` now reports an assignee failure as a warning after the
  issue has been created, preventing retries from creating duplicates.

### Notes

- `tests/test_contracts.py::test_tool_schema_digest` (not run in CI) changes
  with the seven new tools and the `paginated_issue_page` description; no
  existing parameter was removed or retyped.

## [1.3.0] - 2026-10-08

### Added

- **Stateless Streamable HTTP transport** (#87): `MCP_TRANSPORT=streamable-http`
  serves MCP at `MCP_HTTP_PATH` (default `/mcp`) on `MCP_HTTP_HOST`/`MCP_HTTP_PORT`
  (default `127.0.0.1:8080`) with JSON responses and no in-memory sessions, plus
  credential-free `GET /healthz` and `GET /readyz` probes. stdio remains the
  default and is unchanged.
- **Per-request bearer credentials for HTTP** (#88): `MCP_AUTH_MODE` defaults to
  `request` over HTTP. Every MCP request must carry `Authorization: Bearer
  <token>`; the token is bound to that request only (`contextvars`) and is never
  copied to the process environment, a global cache or logs. Request mode is
  fail-closed: it never falls back to `GITHUB_TOKEN`, `GH_TOKEN` or
  `gh auth token`. Optional `MCP_CLIENT_KEY` (`X-MCP-Client-Key`, constant-time
  comparison) and `MCP_ALLOWED_TOKEN_PREFIXES` (default `ghu_,github_pat_`,
  rejecting classic `ghp_` tokens). Shared-token HTTP requires
  `MCP_ALLOW_SHARED_TOKEN=true`. Failures return a generic `401` with
  `WWW-Authenticate: Bearer`.
- **Response-quality diagnostics:** added ten read-only tools for repository health, PR lifecycle, issue activity, workflow diagnostics, check conclusions, label/milestone consistency, issue metadata, closure readiness, explicit pagination, and safe target diagnostics. All outputs are bounded and automation-friendly.
- **`update_pull_request` tool** (issue #65): updates an existing pull request
  via the GitHub REST endpoint `PATCH /repos/{owner}/{repo}/pulls/{pull_number}`
  through the existing `gh` client. Required `pull_number` plus optional
  `title`, `body`, `base`, `state`, and `maintainer_can_modify`; requires at
  least one update field, validates `state` (`open`/`closed`), sends only the
  supplied fields, and returns the PR number, canonical URL, title, head/base,
  draft/state, and the list of updated fields. Full tool surface is now 130 at
  `MCP_ACCESS_LEVEL=full`.

### Changed

- **Consolidated the ten open Dependabot updates into one change.** Runtime:
  `fastmcp` 3.2.0 → 4.0.9, `pydantic` 2.11.7 → 2.13.5, `pydantic-settings`
  2.8.1 → 2.15.0 (`httpx` unchanged at 0.28.1). Tests: `pytest` 8.4.1 → 9.1.1,
  `pytest-asyncio` 1.1.0 → 1.4.0. Pinned actions: `github/codeql-action`
  (`init` and `analyze`) v4.37.7 → v4.38.2, `actions/download-artifact`
  v4.3.0 → v8.0.1 (both call sites), `crazy-max/ghaction-github-labeler`
  v5.0.0 → v6.0.0, `zizmorcore/zizmor-action` v0.6.2 → v0.6.4. Every action
  stays pinned by commit SHA; no pin was relaxed to a tag or branch.
- **Rebaselined the stable tool-schema digest for fastmcp 4.** The frozen
  digest in `tests/test_contracts.py` moved because fastmcp 4 parses the
  Google-style docstring instead of appending it verbatim. Verified field by
  field across all 140 tools: no tool added, removed or renamed; every
  `output_schema` byte-identical; 44 descriptions no longer carry the
  `Args:`/`Returns:` sections; and 3 input schemas (`create_project_item`,
  `discover_ids`, `edit_issue`) gained per-parameter `description` keys from
  those parsed docstrings. The change is purely additive documentation — no
  parameter was added, removed, retyped, or moved between required and
  optional — so the contract callers depend on is unchanged.

### Fixed

- **Corrected a misleading action pin comment.** `labels-sync.yaml` pinned
  `crazy-max/ghaction-github-labeler@de749cf` but annotated it `# v5.3.0`;
  that commit is in fact **v5.0.0** (v5.3.0 is `24d110a`). The comment now
  matches the SHA it documents.
- **`create_project_item` reported "Failed to create issue" for an issue that
  already existed.** `gh issue create --assignee` creates the issue and only
  then sets assignees; when the token may not assign (e.g. a fork contributor
  on the upstream repository) gh exited non-zero and a retry created a
  duplicate. Assignees are now applied with a separate `gh issue edit
  --add-assignee` call after creation, and a failure there is returned as a
  `warnings` entry on the successful response (and appended to later
  partial-failure messages) instead of an error.

## [1.2.0] - 2026-09-28

### Added

- **Stable contract guard:** `tests/test_contracts.py` freezes the public tool
  name, description, input-schema, and output-schema digest.
- **Repository quality workflows:** PR title/branch checks, YAML and shell
  linting, security audits, declarative label sync, Dependabot, and optional
  documentation-to-Wiki synchronization.
- **Stability policy:** compatibility and deprecation rules are documented in
  `docs/STABILITY.md`.

### Changed

- Corrected public generated headings and comments to English while retaining
  Spanish heading parsing for existing issue bodies.
- Clarified in `docs/HARDENING_200.md` that completed architecture items are
  applied and remaining entries are backlog, not missing release functionality.

## [1.1.1] - 2026-09-27

### Fixed

- **`sync_closed_items_to_done` was not idempotent on boards whose columns carry
  no emoji** (issue #44). Terminal columns (`keep_statuses` + `done_status`)
  were compared by exact name, so with the default `✅ Done` / `🗑️ Trash` a
  bare `Done` column made every finished card a candidate on every run. They
  are now compared emoji- and case-insensitively, the same rule `update_field`
  uses to resolve an option.
- **`edit_issue` hid which resource was not found** (issue #47). Every
  "not found" from `gh issue edit` became "Issue #N or referenced resource not
  found", even when the issue existed and a label was missing. The message now
  carries gh's own reason (e.g. `'chore' not found`).

## [1.1.0] - 2026-09-27

### Added

- **Release workflow**: a `vX.Y.Z` tag verifies the tag against
  `core/version.py` and a CHANGELOG section (`scripts/release_notes.py`),
  runs the tests, builds `linux/amd64` + `linux/arm64`, pushes
  `ghcr.io/jersonmartinez/mcp-github-projects` (`X.Y.Z`, `X.Y`, `latest`) and
  publishes the GitHub release. `core/version.py` is the single source of the
  version; `server_info` reports it and the MCP handshake advertises it. See
  `docs/RELEASING.md`.

- **Documentation drift guard + invoke-every-tool test** (issue #36).
  `docs/TOOLS.md` is generated from the live registry by
  `scripts/gen_tool_docs.py` (name, access tier, capabilities, summary);
  `tests/test_tool_docs.py` fails when it is stale, when a tool is missing
  from it or has no description, and invokes **every** registered tool through
  a real FastMCP client with schema-derived arguments against injected fakes,
  requiring a structured `{"ok": ...}` envelope from each.

- **Board structure tools** (issue #26): `set_field_options` (plan by default;
  preserves option ids so items keep their values, keeps unlisted options
  unless `remove_missing` + `confirm`), `list_project_views`,
  `create_project_view`. The public API gained `updateProjectV2Field`
  single-select options and `createProjectV2View` (verified by introspection),
  so the earlier "Status columns cannot be provisioned" limit no longer holds.

- `GH_PROJECT_BACKEND_ASSIGNEE` / `GH_PROJECT_FRONTEND_ASSIGNEE` settings for
  `suggest_issue_assignee`.

- **GitHub Actions / checks tools** (issue #32, epic #5) in `tools/ci/actions.py`:
  read — `list_workflows`, `list_workflow_runs`, `get_workflow_run` (jobs +
  failed steps), `get_pr_checks` (check runs + commit statuses on the PR head,
  `overall` = passed/failed/pending/**none**), `get_job_logs` (bounded tail,
  ANSI escapes stripped, secrets redacted); write — `rerun_workflow_run`
  (failed jobs or whole run) and `dispatch_workflow` (`workflow_dispatch` with
  ≤ 10 string inputs). New capabilities `actions.read` / `actions.write`
  classify them for `MCP_ACCESS_LEVEL`; `owner`/`repo` overrides honour
  `GH_PROJECT_SCOPE_LOCK`. Lets the MCP verify a PR's CI without `gh pr
  checks`. Tool count: 119 → 126 at `full`.

- **Access levels (`MCP_ACCESS_LEVEL`)** — `read` | `write` | `full`, default
  `write` (issue #34, epic #33). Governs which tools the server registers:
  `read` exposes only read-only tools, `write` keeps today's create/update/
  close/archive surface (nothing removed), and `full` additionally exposes
  five permanent-delete tools. Every registered tool is classified read/write/
  delete in `core/access.py` (derived from `core/capabilities.py`, the single
  source of truth), and a test asserts every registered tool is classified.
  The variable is `MCP_`-prefixed (parity with mcp-monday-projects).

- **Permanent-delete tools** — `delete_project_item` (deleteProjectV2Item),
  `delete_issue` (deleteIssue), `delete_issue_comment`, `delete_label`,
  `delete_milestone`. Exposed ONLY at `MCP_ACCESS_LEVEL=full`; each refuses
  unless called with `confirm:true`, stating the deletion is permanent and
  pointing to the reversible alternative (`close_issue`, `archive_project_item`,
  `close_milestone`, …). Tool count at `full`: 114 → 119.

- **Scope lock (`GH_PROJECT_SCOPE_LOCK`)** — `true` | `false`, default `false`
  (parity with mcp-monday-projects' `MONDAY_WORKSPACE_ID`). When `true`, every
  tool is confined to the configured `GH_PROJECT_ORG_NAME` /
  `GH_PROJECT_REPO_NAME` / `GH_PROJECT_PROJECT_NUMBER`; a call targeting any
  other owner/repo/project is refused with a typed `ScopeLockError` naming the
  variable, before any mutation. Repository/project creation is disabled while
  the lock is on.

- **`server_info` diagnostics tool** — reports the effective access level,
  scope lock, tool-exposure counts, and configured target (no credentials).

- **`.env.example`** gains boxed *Access level* and *Scope lock* sections plus a
  commented *Access level examples* block with read-only / write / full presets.

- `sync_closed_items_to_done` — board-reconciliation tool that moves items whose
  linked issue/PR is CLOSED or MERGED to the Done column (skips items already in a
  terminal column). Supports `dry_run` preview and `issue_or_pr_number` scoping.
  GitHub does not auto-advance a card to Done when its PR merges, so cards
  otherwise linger in *In Progress*; this tool reconciles them in bulk.
  Tool count 104 → 105.

### Changed

- **`make build` now tags `mcp-github-projects:latest`**, the name every
  README/SETUP example and client configuration uses (and the GHCR package
  name). The Makefile alone used `github-project-mcp:latest`; retag an old
  local image with `docker tag github-project-mcp:latest mcp-github-projects:latest`.

- **Docs audit** (issue #37): removed leftovers from the project this server
  was extracted from (a `profiles/factib.env` hint that pointed to a missing
  file, a `factib_backend` container, an `app.mcp.github_project` module path,
  an IDE-specific architecture diagram, personal logins and dated sprint names
  in examples); USAGE now defers the full list to TOOLS.md and documents that
  Status/Priority values are read from the board; CAPABILITIES replaces its
  hand-maintained (and already drifted) per-tool matrix with the generated
  one; GRAPHQL_REFERENCE lists the new operations; README drops a link to a
  wiki that does not exist; AGENTS no longer names pointer files that are not
  in the repo; the unused `scripts/check_sync.sh` (compared against an
  embedded copy in another repository) is removed.

- **Uniform tool-argument convention** (issue #4). Every tool now accepts
  flat arguments (`{"issue_number": 1}`) and still unwraps a legacy
  `{"params": {...}}` wrapper, so clients no longer need to know per tool
  which shape to send. The advertised input schema is the flat one (real
  fields and `required` list) plus an optional deprecated `params` object.
  Validation still runs against each tool's own models (types, constraints,
  model validators unchanged); failures name the field and the expected
  shape. Applied centrally in `core/arguments.py` at registration.
  `scripts/mcp_call.py` sends flat args by default (`--wrap` for the legacy
  form; `--flat` is a no-op).

- **Architecture: HARDENING_200 items 6-8** (issue #35, epic #33), no change to
  any tool name or input schema (byte-identical `tools/list` at every access
  level):
  - `core/factory.py::ServiceFactory` is now the single construction point for
    `GraphQLClient`, `GHCLIClient`, `CacheManager` and the services. It replaces
    69 inline constructions in 23 tool modules; a test fails if a tool builds
    one inline again. Tests inject fakes with `use_service_factory(...)`.
  - `core/protocols.py` adds the `GraphQLExecutor` and `GHCLIRunner`
    protocols; services and helpers are typed against them, and a contract test
    checks the real clients still match.
  - `core/context.py` runs every tool call in a `RequestContext`. Its
    `correlation_id` prefixes each stderr log line of the call and is returned
    as the new `ToolError.correlation_id` field.

- `server.py` registration is now gated by `MCP_ACCESS_LEVEL`: only tools
  exposed at the configured level are registered. `scripts/count_tools.py`
  seeds a dummy target + `MCP_ACCESS_LEVEL=full` so the structural count stays
  deterministic and env-independent (verifies the full 119-tool surface).

- `sync_closed_items_to_done` now scans the board **exhaustively** — it pages the
  entire board past `GH_PROJECT_MAX_ITEMS` (via the new
  `ProjectService.list_all_items`), so boards with more than 200 cards are fully
  reconciled in a single call, including the `issue_or_pr_number` scope. The
  previous `scan_capped`/`max_items` response fields are removed (no longer
  meaningful). `_fetch_all_items` gains an `exhaustive` flag with a large safety
  ceiling.

- `_ITEMS_FRAGMENT` (list-items GraphQL) now selects the content `state` and a
  `PullRequest` block, and `ProjectItem` gains a `content_state` field
  (OPEN/CLOSED/MERGED). PR-typed items are now parsed instead of skipped.

### Fixed

- **Status option matching** — `move_to_done`, `move_to_trash` and
  `move_to_status` now resolve a bare name against an emoji-prefixed option
  (`Done` → `✅ Done`) when the match is unique; before, boards with emoji
  options rejected `move_to_done` outright.

- **60 capability-suite tools advertised an empty description** to MCP
  clients; each now has an accurate one-line summary (written against the
  implementation, e.g. `find_stale_issues` = no assignee or no update
  timestamp).

- **`suggest_issue_assignee` hardcoded two personal logins**; it now reports
  the area and suggests only a configured login.

- **Plan-only helpers were classified as write** (`project_set_default_*`,
  `project_bulk_*_by_filter`, `project_sync_issue_metadata`,
  `project_import_markdown`, `auto_triage_issue`): they never mutate, so they
  are read tools and available at `MCP_ACCESS_LEVEL=read`.

- **Clean fail-fast on misconfiguration** (issue #3). Starting the server with
  missing project context or an invalid setting no longer ends in a pydantic
  traceback: both `python server.py` and `python -m` print one
  `Configuration error: …` line to stderr and exit with code `2` (distinct
  from `1`, auth failure). Covered by subprocess tests in
  `tests/test_fail_fast.py`.
## [1.0.0] - 2026-08-20

### Added

- Initial stable release with 100 registered FastMCP tools
- 40 core operational tools for GitHub Project V2 management
- 60 capability suite tools (issue quality, comments, reporting, planning, strategy, roadmaps)
- Standalone Docker image with Python 3.12 and stdio transport
- CI/CD pipeline (`mcp-ci.yaml`) with build, syntax check, tests, and tool count verification
- Comprehensive documentation in `mcp/docs/`
- Support for environment-based configuration (`GH_PROJECT_ORG_NAME`, `GH_PROJECT_REPO_NAME`, `GH_PROJECT_PROJECT_NUMBER`)
- Dry-run mode for mutation-capable tools
- GraphQL and `gh` CLI dual-client architecture

## Unreleased

- Add merge-readiness, branch comparison, promotion, ruleset, Project progress,
  body-section, bot-comment, rollup, consistency, stale-branch, and base-branch
  diagnostics for larger GitHub programs.
- Add idempotent PR reference keywords, repository filtering, add-item argument
  compatibility, and validation-aware REST error responses.
