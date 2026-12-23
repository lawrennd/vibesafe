---
id: "2026-12-23_cip001B-phase3-whats-next-branch"
title: "CIP-001B Phase 3: whats-next branch display and next-steps"
status: "Completed"
priority: "Medium"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "features"
related_cips: ["001B"]
owner: "Neil Lawrence"
dependencies: ["2026-12-23_cip001B-phase0-status-buckets", "2026-12-23_cip001B-phase1-validator-branch"]
tags:
  - backlog
  - whats-next
  - branches
---

# Task: CIP-001B Phase 3 — whats-next branch display

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

Show where in-flight CIP work lives, from any checkout, without network access or auto-checkout.

## Acceptance Criteria

- [x] Accepted / In Progress CIPs show `branch: …` when declared
- [x] Next-steps: when the current checkout is not a CIP's declared branch, suggest switching or using its worktree (do not checkout)
- [x] On the default branch with branch-declared CIPs, note that living work is on those branches
- [x] Default branch detected without network: `refs/remotes/origin/HEAD`, falling back to `main` (moved from Phase 1, which only needs the current branch)
- [x] Optional local peek: if the branch exists locally, show the CIP's status on that branch; skip silently if absent
- [x] Optional: list local worktrees (`git worktree list --porcelain`) next to their CIP when the branch matches
- [x] No `git fetch` or other network side effects
- [x] Tests with a temporary repository fixture

## Implementation Notes

- `scan_cips` records `branch`; a separate `annotate_cip_branches` adds `branch_exists`, `branch_status` (read with `git show` from the local branch) and `worktree`, plus `branch_context` (current and default branch). It is skipped under `--no-git`. `get_git_status` is unchanged.
- Default-branch fallback checks for a local `main`, then `master`, before defaulting to `main`.
- "Break down accepted CIP … into backlog tasks" is skipped when the CIP's work branch already shows it past Accepted, and names the work branch otherwise.

## Related

- CIP: 001B, CIP: 000A

## Progress Updates

### 2026-12-23
Task created at Ready on the CIP-001B work branch after acceptance.

### 2026-12-23
Completed. Eleven tests written first (nine failing), then implemented. Full suite 270 passed. Checked by hand from both checkouts: on main, CIP-001B shows its branch, "In Progress on branch" and its worktree, with a landmark note and a "use its worktree" step; on the work branch, no switch suggestion.
