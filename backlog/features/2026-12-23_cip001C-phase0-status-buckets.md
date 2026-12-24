---
id: "2026-12-23_cip001C-phase0-status-buckets"
title: "CIP-001C Phase 0: whats-next In Progress / Rejected / Deferred CIP buckets"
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
  - whats-next
  - cip-status
---

# Task: CIP-001C Phase 0 — whats-next status buckets

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

Prerequisite for branch-aware status. `scan_cips` in `scripts/whats_next.py` buckets only proposed / accepted / implemented / closed, so CIPs with status `In Progress`, `Rejected` or `Deferred` vanish from the CIP list while next-steps already read `by_status['in_progress']`. Populate those buckets, show them in output, and keep next-steps consistent.

This resolves `backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md`; update that task when done.

## Acceptance Criteria

- [x] `scan_cips` populates `in_progress`, `rejected`, `deferred`
- [x] CIP output shows In Progress CIPs (and Rejected/Deferred, compactly)
- [x] Next-steps use the populated `in_progress` bucket
- [x] Tests written first for each status (validation-led)
- [x] Linked bug task updated

## Implementation Notes

Canonical copy is `templates/scripts/whats_next.py` (tests load it directly); `scripts/whats_next.py` is a gitignored install artifact, refreshed by the installer.

## Related

- CIP: 001C
- Bug: `backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md`

## Progress Updates

### 2026-12-23
Task created at Ready on the CIP-001C work branch after acceptance.

Completed. Five tests written first (four failed as expected; the next-steps test already passed once fed data). `scan_cips` now uses a `CIP_STATUSES` tuple and `normalize_status`; a `_status_from_checklist` helper replaces the first-ticked-word regex (which mis-read "In Progress" as "in" and reported a cumulatively ticked CIP as Proposed). 243/243 tests pass. On VibeSafe itself, CIP-0011 and CIP-001A (both In Progress) reappear in `whats-next` alongside CIP-001C.
