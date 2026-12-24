---
id: "2026-12-23_cip-number-collision"
title: "Two different CIPs numbered 001B"
class: 1
owner: "Neil Lawrence"
status: "Closed"
created: "2026-12-23"
last_updated: "2026-12-24"
incident_date: "2026-12-23"
spawned_cips: ["001C"]
spawned_backlog: ["2026-12-23_cip001C-phase5-number-collision", "2026-12-23_cip001C-phase6-worktree-tooling"]
spawned_requirements: []
tags:
  - coe
  - cip
  - numbering
  - git
---

# CoE: Two different CIPs numbered 001B

> **Correction of Error** (CIP-0016). CoEs are orthogonal to the WHY→WHAT→HOW→DO
> hierarchy. They examine where the hierarchy broke and produce items at the appropriate
> level to fix it. The CoE itself does not implement fixes — it produces outputs (CIPs,
> backlog tasks, requirements, tripwires) that are implemented separately.
>
> Blameless: focus on process, tooling, and design — not people.

## Summary

On 2026-12-23 two sessions gave the number CIP-001B to different CIPs. "Native Claude Code and Codex Setup" was proposed in one session and merged to the remote default branch at 12:52 (PR #14). At 13:14 another session committed "CIP-Owned Work Branches" as CIP-001B — a draft held uncommitted on the maintainer's machine since October — together with CIPs 001C to 001F, to the local default branch only, without fetching first. The collision was found about eight hours later, when the session-start step of the very CIP involved (fetch and compare with the remote) ran before its dogfood phase. Nothing had been pushed, so the impact stayed local: the published CIP kept 001B and the five local CIPs were renumbered to 001C–0020 and merged with the remote, at the cost of about an hour of rework. Recurrence will be prevented by choosing numbers against the remote, asking the human to push straight after a Proposed or acceptance commit, and a validator warning when a local CIP id exists on the fetched remote with a different title (proposed CIP-001C Phase 5).

## Severity

**Class**: 1

- Maintainer workflow impact; no external users affected because the colliding local commits were never pushed.

**Blast radius**: The VibeSafe repository's local default branch, the CIP-001B (now 001C) work branch and worktree, cross-references between five CIPs, one CoE and seven backlog tasks.

## Impact

Five unpushed CIPs and their work branch carried a number already in use on the remote for about eight hours, during which Phases 0–3 of the work-branch CIP were implemented and committed under the wrong number. Correction required a renumbering commit, two merges, a branch rename, a worktree move, and rewriting labels in code, prompts, templates and tests. Had either side been pushed or opened as a PR first without noticing, links from PR #14 and backlog items to "CIP-001B" would have become ambiguous on the public repository.

## Timeline

- 2026-10-28 — "CIP-Owned Work Branches" drafted locally as CIP-001B; left uncommitted.
- 2026-12-23 12:43 — Another session commits "CIP-001B: Propose native Claude Code and Codex setup" on branch `cip001b-claude-codex-setup`.
- 2026-12-23 12:52 — PR #14 merged to the remote default branch; CIP-001B is now published.
- 2026-12-23 13:14 — CoE `2026-12-23_recurring-agent-corrections` commits the local CIP-001B draft and new CIPs 001C–001F to the local default branch (`30406ee`). No fetch beforehand; not pushed.
- 2026-12-23 16:28 — Local CIP-001B accepted with `branch: cip001B-cip-owned-work-branches` (`3f6357a`); worktree created; Phases 0–3 implemented on the branch over the next hours.
- 2026-12-23 ~20:50 — Phase 4 session start: `git fetch` shows `origin/main` five commits ahead, including the other CIP-001B. Work stopped; the maintainer chose the resolution.
- 2026-12-23 ~21:00 — Renumbered on local main (`9784439`), merged `origin/main` (`7f9dead`), renamed the branch and worktree to `cip001C-…`, merged main into the branch (`b5240af`), renumbered branch artifacts (`825763f`).

## Evidence / metrics

- `git log main..origin/main` at detection: `2fafd3b`, `c0a89b5`, `3062d3d`, `b4280e0`, `aedf4fe` (subsequently rewritten on `origin/main` to `082645e`, `c0a89b5`, `d4c7e2f`, `8c742d7`, `2c5ffcc` to remove agent authorship).
- `git merge` of `origin/main` into local main conflicted on `cip/README.md` (both sides listed a CIP-001B).

## What happened

A CIP number was taken from the local checkout's highest number and committed locally as a "number lock", but the lock never reached the remote, and the number had already been taken there by a merge 22 minutes earlier.

## Incident questions

### Detection

1. **When did you learn there was impact?**
   - About eight hours after the colliding commit, at the start of the CIP's dogfood phase.
2. **How did you learn there was impact?**
   - The session-start step in the new prompts ("fetch, then compare the default branch with its remote") showed the other CIP-001B in `git log main..origin/main`. Neither the validator nor `whats-next` could see it: both read only the local tree.
3. **How can we reduce the time-to-detect in half?**
   - Validator warning when a CIP id exists on the fetched `origin/<default>` with a different title; `whats-next` note when unpushed commits add or accept CIPs. Either would have fired at the next fetch, rather than only when a human-driven session start happened to run.

### Diagnosis

4. **What was the underlying cause of the impact?**
   - Numbers were chosen against the local default branch without fetching, and the "commit to main to lock the number" practice treats a local commit as a lock although it is invisible to every other session until pushed.
5. **Was an internal activity underway during the incident?**
   - Yes: two concurrent agent sessions in different tools (Cursor and Claude Code) on the same repository, one producing a CoE with several new CIPs, the other a CIP and installer fixes.
6. **How can we reduce the time-to-diagnose in half?**
   - The collision warning should name both titles and the remote ref, which is all the diagnosis needed.

### Mitigation

7. **When did impact return to pre-incident levels (or when will it)?**
   - Locally on 2026-12-23 after the renumber and merges. Fully once local main is pushed, so the new numbers are locked on the remote.
8. **How does the owner know the system/process is properly restored?**
   - `git grep` shows no remaining references to the old numbers outside the published CIP-001B and its bug reports; validator and test suite pass on both checkouts; `whats-next` shows CIP-001C with its renamed branch and worktree.
9. **How did you determine where and how to mitigate?**
   - The CIP already merged on the remote, with a PR linking to it, kept the number; the unpublished CIPs moved. Merge rather than rebase, per CIP-001C's integration policy.
10. **How can we reduce the time-to-mitigate in half?**
    - A written collision procedure (proposed in CIP-001C) and renumbering as a named freeze exception remove the decision overhead; the mechanical rename is a short script.

## 5 Whys

1. **Why** did two CIPs get number 001B?
   - Because one was committed locally after the other was published, without checking the remote.
2. **Why** was the remote not checked?
   - Because the practice "commit the CIP to main to lock its number" assumes the default branch is shared, and nothing prompts a fetch before numbering or a push after.
3. **Why** does a local commit not lock the number?
   - Because other sessions — here a different tool on another clone — only see commits that reach the remote, and pushing is (correctly) an outward action agents do not take on their own.
4. **Why** did a draft from October still lack a committed number?
   - Because the draft stayed uncommitted for two months; the lock only happens at commit-and-push time, so a long-lived draft reserves nothing.
5. **Why** did no tooling notice?
   - Because the validator and `whats-next` read only the local tree; neither compares CIP ids against the fetched remote.

**Root cause(s)**: Number locking was specified as a local commit when it can only work as a commit on the shared remote, and no step or check connects choosing a number to the remote's state.

## Traceability artifacts missing or incorrect

- [ ] Missing tenet (WHY)
- [ ] Missing requirement (WHAT) — REQ-0012 already requires concurrent CIP work without silent collision
- [x] Missing CIP (HOW) — CIP-001C did not say how a number is locked or what to do on collision
- [ ] Missing backlog task (DO)
- [ ] Incorrect/forbidden link direction
- [x] Template/runtime drift — merging the remote left gitignored runtime copies stale and blocked the pre-commit hook in both checkouts
- [x] Other: no tripwire comparing local CIP ids with the remote

Related observation, not caused by this incident: the two commits on the remote from the other session (`aedf4fe` and `b4280e0`) were authored `Claude <noreply@anthropic.com>`, against the maintainer's rule that agents are never credited in git history. At the maintainer's request, published history on `origin/main` and `origin/cip001b-claude-codex-setup` was rewritten to attribute them to Neil Lawrence (`2c5ffcc`, `8c742d7`; merged as `d4c7e2f`, `082645e`). On 2026-12-24 the maintainer also asked for the two `Generated with [Claude Code]` message lines (from 2026-01-04, in the commits titled "Add \"Why the Process?\" section to README" and "Fix broken tenet reference in req000D") and a `Co-authored-by: Cursor` trailer (in the commit titled "Add frontmatter to cip0013-compression checklist") to be removed. Those two further rewrites changed every descendant hash on `origin/main`, `origin/cip001b-claude-codex-setup` and `origin/fix-installer-venv-and-tenet-template`; trees, authors and dates are unchanged, and the hashes quoted in this CoE and in the Phase 4 task were updated to match. Prevention is covered by CIP-001D (agent conduct; opt-in commit-msg hook).

## Follow-up outputs

### Backlog tasks

- [x] Collision tripwire, push prompt and numbering procedure — owner: Neil Lawrence — `backlog/features/2026-12-23_cip001C-phase5-number-collision.md` (on branch `cip001C-cip-owned-work-branches`, Proposed)
- [x] Worktree-friendly hook fallback and `.gitignore` entry — owner: Neil Lawrence — `backlog/infrastructure/2026-12-23_cip001C-phase6-worktree-tooling.md` (on the same branch, Proposed)

### CIPs

- [x] Amend CIP-001C: "Locking a CIP number", renumbering as a freeze exception, worktree bootstrap, Phases 5 and 6 — owner: Neil Lawrence — `cip/cip001C.md` on the work branch (proposed amendment)

### Requirements

- None; REQ-0012 covers the outcome.

### Validation tripwires

- [x] Warn when a CIP id exists in `origin/<default>` with a different title — owner: Neil Lawrence — `validate_vibesafe_structure.py` (CIP-001C Phase 5)

## Checklist

- [x] Severity class assigned
- [x] Single-threaded owner named
- [x] Summary written (stand-alone)
- [x] Impact documented
- [x] Timeline documented (required Class 1+; optional Class 0)
- [x] Incident questions answered (Detect / Diagnose / Mitigate)
- [x] 5 Whys completed (abbreviated OK for Class 0; full for Class 1+)
- [x] Missing/incorrect traceability artifacts identified
- [x] Follow-up outputs listed with owners (and created)
- [x] CoE status updated to Analysed once outputs are created
- [x] CoE status updated to Closed once outputs are implemented
