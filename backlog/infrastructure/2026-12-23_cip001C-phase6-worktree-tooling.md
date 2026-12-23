---
id: "2026-12-23_cip001C-phase6-worktree-tooling"
title: "CIP-001C Phase 6: worktree-friendly pre-commit hook and .gitignore entry"
status: "Proposed"
priority: "Medium"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "infrastructure"
related_cips: ["001C"]
owner: "Neil Lawrence"
dependencies: []
tags:
  - backlog
  - worktrees
  - git-hooks
  - installer
---

# Task: CIP-001C Phase 6 — Worktree-friendly tooling

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

A fresh worktree has no gitignored install artifacts, so the pre-commit hook falls back to Poetry, finds no `python-frontmatter`, and blocks every commit. Recorded in the Phase 4 dogfood task.

## Acceptance Criteria

- [ ] Pre-commit hook: when the worktree has no `.venv-vibesafe`, try the main checkout's (`$(git rev-parse --git-common-dir)/../.venv-vibesafe`) before falling back to Poetry
- [ ] Installer-generated `.gitignore` ignores `.venv-vibesafe` without a trailing slash, so a symlinked venv is ignored
- [ ] Bats tests for both
- [ ] Session-start guidance in the canonical prompt already covers bootstrapping a worktree (Phase 2); confirm wording still matches after this change

## Related

- CIP: 001C

## Progress Updates

### 2026-12-23
Created at Proposed on the CIP-001C work branch, alongside the proposed Phase 6 amendment to CIP-001C. Awaiting the author's approval of the amendment.
