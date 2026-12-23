---
author: "Neil Lawrence"
created: "2026-12-23"
id: "001D"
last_updated: "2026-12-23"
status: "Proposed"
compressed: false
related_requirements:
  - "0014"  # Changes Traceable to Prior Planning in the Owning Repository
  - "0006"  # Automated Process Conformance Validation
related_cips:
  - "0016"  # CoE process
  - "0019"  # CIP-Backlog Coverage Check
  - "001B"  # CIP-Owned Work Branches (backlog location)
  - "001A"  # Optional GitHub integration (cross-repo issues)
tags:
  - backlog
  - coe
  - traceability
  - cross-repo
  - prompts
title: "Backlog-First Changes and Routing to the Owning Repository"
---

# CIP-001D: Backlog-First Changes and Routing to the Owning Repository

> **Note**: CIPs describe HOW to achieve requirements (WHAT).
> Use `related_requirements` to link to the requirements this CIP implements.

> **Compression Metadata**: The `compressed` field tracks whether this CIP's key decisions have been compressed into formal documentation. Set to `false` by default. After closing a CIP and updating formal documentation with its essential outcomes, set `compressed: true`.

## Status

- [x] Proposed - Initial idea documented (2026-12-23)
- [ ] Accepted - Approved, ready to start work
- [ ] In Progress - Actively being implemented
- [ ] Implemented - Work complete, awaiting verification
- [ ] Closed - Verified and complete
- [ ] Rejected - Will not be implemented
- [ ] Deferred - Postponed

## Summary

Make "record it, then change it" the default for agents: a backlog task (or CoE for process failures) before any non-trivial code change, a retrospective task when that was skipped, a check for existing CIPs before creating a new one, and routing to the repository that owns the faulty code. Add an advisory check that flags recent code commits with no linked planning artifact.

**Which requirements does this CIP address?** REQ-0014 (primary), REQ-0006 (advisory conformance check).

## Motivation

CoE `2026-12-23_recurring-agent-corrections` records repeated corrections:

- Fixes made directly, followed by "never do that, always backlog first" and a request for a retrospective backlog.
- Bugs fixed with no bug record: "CoE and backlog the bug first", "make sure there's a proper backlog for the bug alongside the fix".
- Workarounds applied in a downstream project for a fault in an upstream library, instead of a backlog in the library.
- New CIPs opened in parallel with an existing CIP that should have been extended or corrected.
- Requirements mixing an outcome with a method, needing to be split.

The current CIP prompt says "plan first" for substantial work, but says nothing about bugs, small fixes, retrospective records, upstream routing, or CIP duplication.

## Detailed Description

### Prompt rules

Added to [`templates/prompts/context-specific/backlog.md`](../templates/prompts/context-specific/backlog.md) as "Backlog first", and cross-referenced from [`cip.md`](../templates/prompts/context-specific/cip.md) and [`coe.md`](../templates/prompts/context-specific/coe.md):

1. **Before a non-trivial code change**, find or create the backlog task (or CIP/CoE) it belongs to. Commit it before the fix (on the default branch for standalone tasks; on the CIP work branch for CIP tasks — see CIP-001B "Backlog location").
2. **Bugs**: create the bug task describing the observed failure first. If the failure is a governance or process error, write a CoE (CIP-0016) and spawn the task from it.
3. **If a change was already made without a record**, create a retrospective task now, with a `retrospective: true` tag and a progress entry saying so. Do not leave the change undocumented.
4. **Trivial changes** (typos, formatting, comment edits) need no task.
5. **Owning repository**: if the fault lives in a dependency, record it there (backlog task in that repo if it uses VibeSafe and is local; otherwise an issue, created only when the human asks per REQ-0013). The local task references the upstream record and any temporary workaround is labelled as such.
6. **Before creating a CIP**, list existing CIPs touching the same area (`./whats-next --cip-only`, grep titles and tags). Prefer extending or correcting an existing Proposed/Accepted CIP; create a new one only for a distinct concern, and link the two via `related_cips`.
7. **Requirements** state outcomes only; if a draft mixes a method in, split it (method → CIP).

### Advisory check

`validate_vibesafe_structure.py --check-commit-traceability` (advisory, off by default in CI):

- Scans the last *N* commits (default 30) on the current branch.
- For each commit touching non-planning files (anything outside `cip/`, `backlog/`, `requirements/`, `coe/`, `tenets/`, docs), it looks for a planning reference: a CIP id (`CIP-XXXX`), a backlog id (`YYYY-MM-DD_slug`), a CoE id, or a planning file changed in the same or an earlier commit on the branch.
- Reports unreferenced commits as information, with the suggestion to add a retrospective task.
- Thresholds (minimum lines changed to count as non-trivial, paths to ignore) are configurable in `.vibesafe/traceability.yml`.

`whats-next` shows a one-line count when the check finds unreferenced commits on the current branch.

### Retrospective tag

Backlog `tags` may include `retrospective`. `whats-next` lists retrospective tasks separately so they are visible as process debt rather than hidden among normal tasks. No schema change: `tags` already exists.

### Tenet tensions

- **Simplicity vs ceremony** — Trivial changes are exempt; the check is advisory and configurable.
- **User autonomy** — Projects set what counts as trivial and which paths to ignore.

### Alternatives considered

1. **Hard pre-commit block on code without a backlog** — Too heavy for exploratory work; rejected.
2. **Rely on PR descriptions for traceability** — Not every change goes through a PR, and PR text is not a VibeSafe landmark; rejected.

## Implementation Plan

1. **Validation first**: fixtures and tests for commit classification and reference detection.
2. **Prompt rules** in `backlog.md`, cross-references in `cip.md` and `coe.md`; regenerate platform files.
3. **Validator** `--check-commit-traceability` with `.vibesafe/traceability.yml`.
4. **whats-next**: unreferenced-commit count and retrospective task listing.
5. **Dogfood** on VibeSafe.

## Backward Compatibility

Additive and advisory. No new required fields.

## Testing Strategy

- Temporary-repository fixtures with referenced, unreferenced and trivial commits.
- Config parsing tests (defaults, ignored paths).
- `whats-next` output tests for the count and retrospective listing.

## Related Requirements

- [REQ-0014](../requirements/req0014_backlog-first-traceability.md)
- [REQ-0006](../requirements/req0006_process-conformance-validation.md)

## Implementation Status

- [ ] Tests for commit classification and reference detection
- [ ] Prompt rules "Backlog first"
- [ ] Validator `--check-commit-traceability`
- [ ] whats-next count and retrospective listing
- [ ] Dogfood on VibeSafe

## References

- CoE `2026-12-23_recurring-agent-corrections`
- CIP-0016 (CoE), CIP-0019 (coverage check), CIP-001B (backlog location)
