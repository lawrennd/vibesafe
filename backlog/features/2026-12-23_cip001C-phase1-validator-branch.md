---
id: "2026-12-23_cip001C-phase1-validator-branch"
title: "CIP-001C Phase 1: validator branch field and branch-aware coverage check"
status: "Completed"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "features"
related_cips: ["001C"]
owner: "Neil Lawrence"
dependencies: ["2026-12-23_cip001C-phase0-status-buckets"]
tags:
  - backlog
  - validation
  - frontmatter
  - branches
---

# Task: CIP-001C Phase 1 — Schema and validator

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

Teach `validate_vibesafe_structure.py` about the optional CIP `branch` field and make the CIP-0019 coverage check follow it.

## Acceptance Criteria

- [x] `branch` added to CIP `optional_fields`
- [x] Advisory warning when `branch` does not match `^cip{id}-` (hex id, case-insensitive)
- [x] Advisory warning when status is Accepted / In Progress and `branch` is absent
- [x] `check_cip_backlog_coverage`: if `branch` is set and the current checkout is not that branch, emit info ("tasks expected on branch …") instead of the missing-tasks warning
- [x] Coverage accepts tasks found on the current checkout or on the declared branch (per CIP-001C "Backlog location"); reading another branch uses `git show`/`git ls-tree`, and is skipped if the branch is absent locally
- [x] Current branch detected without network (default-branch detection moved to Phase 3, where `whats-next` needs it)
- [x] Tests first, in a temporary git repository fixture

## Implementation Notes

Today, running the validator on main warns that CIP-001C has no backlog tasks — that is the false positive this phase removes. Use it as the acceptance check after merge.

Behaviour as implemented:

- Info rather than warning is emitted only when the declared branch is not available locally (or the directory is not a git checkout). When the branch exists locally, its backlog tree is read; if neither it nor the current checkout has tasks referencing the CIP, the warning names the branch.
- Branch checks never raise errors. Under `--strict`, the missing-`branch` advisory fails validation for Accepted / In Progress CIPs without `branch`; in VibeSafe today that is CIP-0011 and CIP-001A.

## Related

- CIP: 001C, CIP: 0019

## Progress Updates

### 2026-12-23
Task created at Ready on the CIP-001C work branch after acceptance.

### 2026-12-23
Completed. Tests in `TestCipBranchField` and `TestCipBacklogCoverageBranchAware` written first (9 failing), then implemented. The `--no-cip-backlog-check` test now asserts on coverage warnings only, since the new branch advisory also fires for its Accepted fixture. Full suite: 259 passed. Validator on the main checkout no longer reports CIP-001C as lacking backlog tasks.
