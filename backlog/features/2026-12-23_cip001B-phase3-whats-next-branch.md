---
id: "2026-12-23_cip001B-phase3-whats-next-branch"
title: "CIP-001B Phase 3: whats-next branch display and next-steps"
status: "Ready"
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

- [ ] Accepted / In Progress CIPs show `branch: …` when declared
- [ ] Next-steps: when the current checkout is not a CIP's declared branch, suggest switching or using its worktree (do not checkout)
- [ ] On the default branch with branch-declared CIPs, note that living work is on those branches
- [ ] Default branch detected without network: `refs/remotes/origin/HEAD`, falling back to `main` (moved from Phase 1, which only needs the current branch)
- [ ] Optional local peek: if the branch exists locally, show the CIP's status on that branch; skip silently if absent
- [ ] Optional: list local worktrees (`git worktree list --porcelain`) next to their CIP when the branch matches
- [ ] No `git fetch` or other network side effects
- [ ] Tests with a temporary repository fixture

## Related

- CIP: 001B, CIP: 000A

## Progress Updates

### 2026-12-23
Task created at Ready on the CIP-001B work branch after acceptance.
