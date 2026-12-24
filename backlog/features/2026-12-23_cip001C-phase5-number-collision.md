---
id: "2026-12-23_cip001C-phase5-number-collision"
title: "CIP-001C Phase 5: CIP number collision tripwire and push prompt"
status: "Completed"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "features"
related_cips: ["001C"]
owner: "Neil Lawrence"
dependencies: []
tags:
  - backlog
  - validation
  - whats-next
  - numbering
---

# Task: CIP-001C Phase 5 — Number collision tripwire and push prompt

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

A CIP number is locked only once its commit reaches the shared remote. Detect collisions with the already-fetched remote default branch, remind the human that unpushed CIP commits have not locked their numbers, and teach agents the numbering and collision procedure. Spawned by `coe/2026-12-23_cip-number-collision.md`.

## Acceptance Criteria

- [x] Validator warns when a CIP id exists in the `origin/<default>` tree with a different title; silent when titles match or the ref is absent; never fetches
- [x] `whats-next` notes when the local default branch has unpushed commits that add or accept CIPs ("numbers not locked until pushed")
- [x] Canonical CIP prompt: choose the next number free on local and `origin/<default>` after a fetch; after Proposed and acceptance commits, ask the human whether to push; collision procedure (first on the remote keeps the number; renumber the other with a note; merge, do not rebase)
- [x] Tests first, in a temporary repository with a fake `origin/main` ref

## Related

- CIP: 001C
- CoE: 2026-12-23_cip-number-collision

## Progress Updates

### 2026-12-23
Created at Proposed on the CIP-001C work branch, alongside the proposed Phase 5 amendment to CIP-001C.

### 2026-12-23
Approved and completed. Added 9 tests first (5 in `TestCipNumberCollision`, 4 in `test_whats_next.py`), verified red (8 failing), then implemented `check_cip_number_collisions` in `validate_vibesafe_structure.py`, `_unpushed_cip_locks` in `whats_next.py`, and section 4b ("Locking a CIP Number") plus updated breakpoints in `templates/prompts/context-specific/cip.md`. All 279 Python tests pass, and `whats-next` on VibeSafe itself flags the unpushed `cip001C`–`cip0020` commits on `main`.

### 2026-12-24
Coverage follow-up on PR #16: Codecov reported 22 untested changed lines (patch 92%). Added 12 tests covering the git helpers' error and skip paths, and the `main()` wiring. A test for unquoted ids exposed a bug: PyYAML reads `id: 0011` as octal 9, so the collision check missed collisions. Collision ids now come from the filename. Removed an unreachable guard in `_unpushed_cip_locks`. Patch coverage is 100% locally; 291 Python tests pass.
