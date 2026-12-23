---
id: "2026-12-23_cip001B-phase1-validator-branch"
title: "CIP-001B Phase 1: validator branch field and branch-aware coverage check"
status: "Ready"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "features"
related_cips: ["001B"]
owner: "Neil Lawrence"
dependencies: ["2026-12-23_cip001B-phase0-status-buckets"]
tags:
  - backlog
  - validation
  - frontmatter
  - branches
---

# Task: CIP-001B Phase 1 — Schema and validator

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

Teach `validate_vibesafe_structure.py` about the optional CIP `branch` field and make the CIP-0019 coverage check follow it.

## Acceptance Criteria

- [ ] `branch` added to CIP `optional_fields`
- [ ] Advisory warning when `branch` does not match `^cip{id}-` (hex id, case-insensitive)
- [ ] Advisory warning when status is Accepted / In Progress and `branch` is absent
- [ ] `check_cip_backlog_coverage`: if `branch` is set and the current checkout is not that branch, emit info ("tasks expected on branch …") instead of the missing-tasks warning
- [ ] Coverage accepts tasks found on the current checkout or on the declared branch (per CIP-001B "Backlog location"); reading another branch uses `git show`/`git ls-tree`, and is skipped if the branch is absent locally
- [ ] Current branch detected without network; default branch from `refs/remotes/origin/HEAD` with fallback to `main`
- [ ] Tests first, in a temporary git repository fixture

## Implementation Notes

Today, running the validator on main warns that CIP-001B has no backlog tasks — that is the false positive this phase removes. Use it as the acceptance check after merge.

## Related

- CIP: 001B, CIP: 0019

## Progress Updates

### 2026-12-23
Task created at Ready on the CIP-001B work branch after acceptance.
