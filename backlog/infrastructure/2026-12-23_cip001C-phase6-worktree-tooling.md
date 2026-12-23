---
id: "2026-12-23_cip001C-phase6-worktree-tooling"
title: "CIP-001C Phase 6: worktree-friendly pre-commit hook and .gitignore entry"
status: "Completed"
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

- [x] Pre-commit hook: when the worktree has no `.venv-vibesafe`, try the main checkout's (`$(git rev-parse --git-common-dir)/../.venv-vibesafe`) before falling back to Poetry
- [x] Installer-generated `.gitignore` ignores `.venv-vibesafe` without a trailing slash, so a symlinked venv is ignored
- [x] Bats tests for both
- [x] Session-start guidance in the canonical prompt already covers bootstrapping a worktree (Phase 2); confirm wording still matches after this change

## Related

- CIP: 001C

## Progress Updates

### 2026-12-23
Created at Proposed on the CIP-001C work branch, alongside the proposed Phase 6 amendment to CIP-001C.

### 2026-12-23
Approved and completed. Added two Bats tests first (`CIP-001C: Generated .gitignore ignores both directory and symlinked .venv-vibesafe` and `CIP-001C: Pre-commit hook in a worktree uses main checkout .venv-vibesafe before poetry`), verified red, then updated `templates/git-hooks/pre-commit`, `scripts/install-minimal.sh`, `.gitignore`, and `templates/prompts/always-apply/vibesafe_general.md`. Installed the updated hook in `.git/hooks/pre-commit`. All 56 Bats tests and 279 Python tests pass.
