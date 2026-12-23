---
id: "2026-12-23_cip001B-phase0-status-buckets"
title: "CIP-001B Phase 0: whats-next In Progress / Rejected / Deferred CIP buckets"
status: "Ready"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "features"
related_cips: ["001B"]
owner: "Neil Lawrence"
dependencies: []
tags:
  - backlog
  - whats-next
  - cip-status
---

# Task: CIP-001B Phase 0 — whats-next status buckets

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

Prerequisite for branch-aware status. `scan_cips` in `scripts/whats_next.py` buckets only proposed / accepted / implemented / closed, so CIPs with status `In Progress`, `Rejected` or `Deferred` vanish from the CIP list while next-steps already read `by_status['in_progress']`. Populate those buckets, show them in output, and keep next-steps consistent.

This resolves `backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md`; update that task when done.

## Acceptance Criteria

- [ ] `scan_cips` populates `in_progress`, `rejected`, `deferred`
- [ ] CIP output shows In Progress CIPs (and Rejected/Deferred, compactly)
- [ ] Next-steps use the populated `in_progress` bucket
- [ ] Tests written first for each status (validation-led)
- [ ] Linked bug task updated

## Implementation Notes

Edit the canonical copy under `templates/scripts/` if `whats_next.py` is mirrored there, then sync to `scripts/`, as for CIP-001A.

## Related

- CIP: 001B
- Bug: `backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md`

## Progress Updates

### 2026-12-23
Task created at Ready on the CIP-001B work branch after acceptance.
