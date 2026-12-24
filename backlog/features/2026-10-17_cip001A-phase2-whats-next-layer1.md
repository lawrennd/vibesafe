---
id: "2026-10-17_cip001A-phase2-whats-next-layer1"
title: "CIP-001A Phase 2: whats-next Layer 1 GitHub enrichment and --no-github"
status: "Completed"
priority: "High"
created: "2026-10-17"
last_updated: "2026-12-24"
category: "features"
related_cips: ["001A"]
owner: "Neil Lawrence"
dependencies:
  - "2026-10-17_cip001A-phase0-normalization"
  - "2026-10-17_cip001A-phase1-templates-prompts"
tags:
  - backlog
  - github
  - whats-next
---

# Task: CIP-001A Phase 2 — whats-next Layer 1 enrichment

## Description

Implement eligibility probe (`gh` on PATH, GitHub remote, successful `gh auth status`) and Layer 1 linked enrichment in `whats-next`: for CIP/backlog/CoE artifacts with GitHub IDs, resolve title/state via `gh` and display compactly. Add `--no-github`. Fail open when GitHub is unavailable.

## Acceptance Criteria

- [x] GitHub section/enrichment appears only when eligibility probe passes
- [x] Linked issues/PRs/discussions show number, title, and state when resolvable
- [x] Missing `gh` / auth / non-GitHub remote → no error, no GitHub section
- [x] `--no-github` skips all GitHub calls
- [x] Tests mock `gh`; CI does not require live GitHub
- [x] Templates/scripts and installed `scripts/whats_next.py` stay in sync per project convention

## Implementation Notes

Prefer batching/`gh` call caps within a single run. Discussions may need `gh api`. Reuse Phase 0 normalization helpers.

## Related

- CIP: 001A
- Related CIP: 000A, 0017

## Progress Updates

### 2026-10-17

Task created at Ready after CIP-001A acceptance.

### 2026-12-24

Completed on `cip001A-optional-github-integration`, tests first in `tests/test_whats_next_github.py` (all `gh` calls mocked through `run_command` and `shutil.which`). `whats_next.py` gains `github_eligible()` (gh on PATH, origin on github.com or a `github.*` Enterprise host, `gh auth status` succeeds), `github_refs()` (reuses the validator's `normalize_github_refs`, so the Phase 0 rules have one home), `GitHubResolver` (per-run cache, 25-call budget, failures return None), `annotate_github()` and a compact `— PR #16 merged "title"` suffix on listed CIPs, backlog items and CoEs. `--no-github` skips the probe entirely. 326 Python tests pass.
