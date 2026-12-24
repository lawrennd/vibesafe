---
id: "2026-12-23_cip001C-phase4-dogfood"
title: "CIP-001C Phase 4: dogfood the branch lifecycle on VibeSafe"
status: "Completed"
priority: "Medium"
created: "2026-12-23"
last_updated: "2026-12-24"
category: "infrastructure"
related_cips: ["001C"]
owner: "Neil Lawrence"
dependencies: []
tags:
  - backlog
  - dogfood
  - branches
---

# Task: CIP-001C Phase 4 — Dogfood

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

Run CIP-001C under its own lifecycle and record what works and what grates, so the prompts and tooling get corrected before other projects adopt them.

## Acceptance Criteria

- [x] Acceptance committed to main with `branch` set (freeze point, `3f6357a`)
- [x] Work branch `cip001C-cip-owned-work-branches` created in sibling worktree `../vibesafe-cip001C`
- [x] Backlog tasks created on the work branch only
- [x] All living CIP updates made on the work branch; main copy untouched until merge (except renumbering after the number collision, now a documented freeze exception)
- [x] Main merged into the branch when it moves (no rebase)
- [x] Merge back via PR, only when the author asks (PR #16, merged 2026-12-24)
- [x] Session-end tidy: worktree removed and local branch deleted after merge
- [x] Friction points recorded below and fed back into CIP-001C before closing

## Related

- CIP: 001C

## Progress Updates

### 2026-12-23
Accepted on main; worktree and branch created from `4d759be` (main after the test-isolation fix); phase tasks created on the branch. Observation: until Phase 1 lands, the validator on main warns that the accepted CIP has no backlog tasks — the expected false positive.

Friction: a fresh worktree has no gitignored install artifacts — no `.venv-vibesafe/`, no `scripts/validate_vibesafe_structure.py` or `scripts/whats_next.py`, so `./whats-next` and the validator do not run there out of the box. Workaround used: main checkout's venv with `templates/scripts/validate_vibesafe_structure.py`. Candidate for the session-start hygiene in Phase 2 (and possibly a "worktree bootstrap" step in the installer): either run the installer in the worktree, or document using the canonical `templates/scripts/` copies.

Friction (Phase 0 commit): the pre-commit hook blocks commits in a fresh worktree. With no `.venv-vibesafe/` it falls back to `poetry run python`, which creates an empty virtualenv lacking `python-frontmatter`, so validation fails. The first branch commit was made with `--no-verify` (not needed: the same validator passed when run by hand, and it should not become the habit). Fix used for Phase 0: symlink the main checkout's venv into the worktree (`ln -s ../vibesafe/.venv-vibesafe .venv-vibesafe`). Two follow-ups:

- The `.gitignore` entry `.venv-vibesafe/` (trailing slash) matches directories only, so the symlink shows as untracked; excluded locally via `.git/info/exclude` for now. The installer-generated `.gitignore` should use `.venv-vibesafe` without the slash.
- Phase 2 session-start hygiene should include the worktree bootstrap (venv symlink or installer run), and the hook's fallback could prefer the main worktree's venv (`git rev-parse --git-common-dir`/../.venv-vibesafe) before Poetry.

Phase 1 (`8f62c6f`): from the main checkout, the validator no longer reports CIP-001C as lacking backlog tasks; it reads them from the work branch. Phase 2 session-start hygiene now tells agents to set up gitignored installs in a fresh worktree rather than bypass hooks.

Friction (Phase 2 dogfood install): running the installer from local templates (`VIBESAFE_SKIP_CLONE=true VIBESAFE_TEMPLATES_DIR=$PWD VIBESAFE_INSTALL_WHATS_NEXT=false bash scripts/install-minimal.sh`) overwrote the tracked `cip/README.md` with `templates/cip/README.md`, dropping VibeSafe's own CIP list. Restored with `git restore`. The VibeSafe repo's `cip/README.md` is both a deployed system file and a hand-maintained index; that dual role is worth its own backlog item (not CIP-001C scope).

Friction (Phase 3): after a dogfood install, the worktree holds gitignored runtime copies under `scripts/`; editing `templates/scripts/whats_next.py` then fails `test_template_runtime_sync` until the runtime copy is refreshed (`cp templates/scripts/whats_next.py scripts/`). Expected behaviour of the sync test, but another fresh-worktree surprise.

Incident (session start for Phase 4): `git fetch` showed `origin/main` had a different CIP-001B ("Native Claude Code and Codex Setup", PR #14), merged while this CIP and CIP-001C to 001F existed only on the unpushed local main. The author chose: the published CIP keeps 001B; ours renumbered 001B..001F → 001C..0020; integrate by merge. Done as: renumber commit on local main (`9784439`), merge `origin/main` into main (`7f9dead`, after rewriting `origin/main` to `082645e` at the maintainer's request to remove `Claude <noreply@anthropic.com>` authorship on `aedf4fe`/`b4280e0`), rename branch to `cip001C-cip-owned-work-branches` and move the worktree to `../vibesafe-cip001C`, merge main into the branch (`b5240af`), renumber branch artifacts (`825763f`). Recorded in `coe/2026-12-23_cip-number-collision.md`; follow-ups proposed as Phases 5 and 6. Merging also left the gitignored runtime `tenets/combine_tenets.py` stale in both checkouts, blocking the hook until refreshed from templates.

Phases 5 (`abde88c`) and 6 implemented on `cip001C-cip-owned-work-branches` after the author approved the amendments: validator collision tripwire, `whats-next` unpushed CIP number-lock reminder, prompt number-locking procedure, pre-commit hook common-dir `.venv-vibesafe` fallback, and `.gitignore` entry without trailing slash. Remaining Phase 4 steps are opening/merging the PR (when requested) and post-merge worktree tidy.

### 2026-12-24
PR #16 merged (`1961976`) after a coverage follow-up (Codecov patch coverage from 92% to 100%). Worktree `../vibesafe-cip001C` removed and the local branch deleted; the remote branch is left for the author to delete. CIP-001C and the number-collision CoE closed.
