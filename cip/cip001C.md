---
author: "Neil Lawrence"
created: "2026-10-28"
id: "001C"
last_updated: "2026-12-23"
status: "In Progress"
branch: "cip001C-cip-owned-work-branches"
compressed: false
related_requirements:
  - "0012"  # Concurrent CIP Work Without Silent Collision
  - "0005"  # Clear Understanding of Project Status
  - "0006"  # Automated Process Conformance Validation
  - "0013"  # Human Authorisation for Outward-Facing Agent Actions
related_cips:
  - "000A"  # Project Status Summarizer ("What's Next")
  - "0019"  # CIP-Backlog Coverage Check
  - "001A"  # Optional GitHub Issues/PRs/Discussions Integration
tags:
  - cip
  - git
  - branches
  - concurrency
  - agents
  - whats-next
  - frontmatter
title: "CIP-Owned Work Branches for Concurrent Agent Work"
---

# CIP-001C: CIP-Owned Work Branches for Concurrent Agent Work

> **Renumbered**: drafted and accepted as CIP-001B; renumbered to 001C on 2026-12-23 because 001B was already published for "Native Claude Code and Codex Setup". See `coe/2026-12-23_cip-number-collision.md`.

> **Note**: CIPs describe HOW to achieve requirements (WHAT).
> Use `related_requirements` to link to the requirements this CIP implements.

> **Compression Metadata**: The `compressed` field tracks whether this CIP's key decisions have been compressed into formal documentation. Set to `false` by default. After closing a CIP and updating formal documentation with its essential outcomes, set `compressed: true`.

## Status

- [x] Proposed - Initial idea documented (2026-10-28)
- [x] Accepted - Approved, ready to start work (2026-12-23)
- [x] In Progress - Actively being implemented (2026-12-23, on branch cip001C-cip-owned-work-branches)
- [ ] Implemented - Work complete, awaiting verification
- [ ] Closed - Verified and complete
- [ ] Rejected - Will not be implemented
- [ ] Deferred - Postponed

## Summary

Give each accepted CIP an optional, encouraged work branch. After acceptance, the CIP on the repository default branch is a frozen snapshot of what was envisaged; backlog tasks, CIP updates, and implementation live on that branch. Project status and the structure validator learn to read the `branch` field so default-branch checkouts still show in-flight work without false CIP-0019 coverage warnings.

**Which requirements does this CIP address?** REQ-0012 (primary), REQ-0005 (status includes where work lives), REQ-0006 (process checks remain accurate across branches).

## Motivation

Agentic coding makes concurrent sessions on one repository ordinary. Two agents, or a human and an agent, can edit the same CIP file at once: status ticks, implementation notes, and design refinements all land in `cip/cipXXXX.md`. That file is the most likely conflict, and the current rules do not say *where* CIP work happens.

Today the only branch rule is advisory naming in the CIP prompt (`cip000F-refactor-authentication`). There is no frontmatter field, no rule for when the branch is created, no freeze of the default-branch CIP after acceptance, and no policy for picking up later default-branch commits. `whats-next` reports only the current checkout. CIP-0019 warns that an Accepted CIP has no backlog tasks if those tasks live only on another branch.

The result: agents implement on whatever branch they were started on (often the default branch), CIP landmarks drift, and concurrent work collides silently.

This CIP turns the accepted CIP on the default branch into a **shared landmark** ("this work exists; it lives here") and isolates living work on a named branch. Using the field is encouraged, not required, so projects that do not opt in keep today's behaviour.

## Detailed Description

> **Important**: CIPs should be self-contained design documents (REQ-000D).
> Design rationale, architecture decisions, and technical analysis belong HERE.

### Design principles

1. **Landmark on default, living document on the work branch** — After acceptance, the default-branch CIP is the envisaged snapshot. Further CIP edits happen only on the work branch until merge.
2. **Optional and encouraged** — Same spirit as CIP-001A's GitHub fields. Missing `branch` is valid. Accepted/In Progress without `branch` is an advisory warning, not an error.
3. **Detect the default branch** — Do not hardcode `main`. Use the repository's default branch (for example `git symbolic-ref refs/remotes/origin/HEAD` with a fallback to `main`).
4. **Merge from default, do not rebase by default** — Safer for agents; no rewritten history; no force-push as the default path. Rebase only if the CIP's human author explicitly asks.
5. **Isolation is per CIP, not per agent** — Different CIPs may proceed in parallel. The same CIP branch has one primary session unless the human author coordinates more.
6. **Single-threaded human author** — REQ-0010 still applies. Agents do not become `author`. The human author accepts the CIP, names the branch, and is accountable for what merges.
7. **No new Python dependencies** — Git via existing subprocess patterns in `whats-next` and the validator.

### Why freeze the default-branch CIP

The CIP file is the file most likely to conflict under concurrent agents. If one session updates status and implementation notes on a work branch while another (or a default-branch cleanup) edits the same file on the default branch, the landmark itself conflicts.

Freezing after the acceptance commit means:

- Other default-branch work does not touch that CIP file.
- Git history on the default branch *is* the "envisaged at acceptance" record. No second snapshot file.
- On merge, the living CIP (Implemented/Closed, plus notes) replaces the frozen snapshot. That is expected and desired.

### Lifecycle

1. **Proposed** — Commit the CIP on the default branch. That is the review landmark. Drafting on a throwaway branch first is fine; the Proposed CIP should land on the default branch for review.
2. **Human accepts** — Set `status: Accepted`, set `branch: cipXXXX-kebab-slug`, commit that snapshot to the default branch. That commit is the freeze point.
3. **Fork the work branch** — Create `cipXXXX-kebab-slug` from that commit.
4. **Backlog on the work branch once implementation starts** — Backlog tasks for work that is starting now are created on the work branch after the fork. Backlog tasks for work that is deferred, or that stands alone without a work branch, are committed to the default branch so the record is not lost (see "Backlog location" below).
5. **Living updates on the work branch** — Status → In Progress, implementation checklist, design refinements, code. Agents check out the work branch (a worktree of it is fine). They must not carry this CIP's work on the default branch.
6. **Integrate from default by merge** — When the default branch has moved, merge it into the CIP branch (see policy below).
7. **Merge back** — A PR (or equivalent) brings the living CIP, backlog tasks, and code onto the default branch. The frozen snapshot is replaced.

```
Default branch:  Proposed ──► Accepted + branch field (frozen)
                                      │
                                      ▼
Work branch:                    backlog, In Progress, implementation
                                      │
                                      ▼
Default branch:              merge living CIP + backlog + code
```

### Frontmatter schema

Optional on CIP templates, commented like `blocked_by`:

```yaml
# branch: "cipXXXX-short-slug"  # Optional: work branch after acceptance (CIP-001C)
```

When used:

```yaml
branch: "cip001C-cip-owned-work-branches"
```

**Naming**: `cip{ID}-{kebab-slug}` where `{ID}` is the CIP's four-digit hex id (case-insensitive on the hex digits). This matches the existing prompt convention.

**When to set it**: Encouraged at acceptance, at the same time as `status: Accepted`. Not required on Proposed CIPs.

**Validator**:

- Add `branch` to CIP `optional_fields` in `scripts/validate_vibesafe_structure.py`.
- If `branch` is present and does not match `^cip{id}-` (hex id, case-insensitive), emit an **advisory warning**. Do not fail the project for an optional field.
- If status is `Accepted` or `In Progress` and `branch` is absent, emit an **advisory warning** encouraging the field. Not an error.
- Existing CIPs without `branch` remain valid.

### Committing is not a status change

Committing a CIP (or requirement, or backlog task) to the default branch records it; it does not advance it. A Proposed CIP committed to lock its number stays Proposed. Acceptance is a separate human decision, recorded in its own commit that also sets `branch`. Agents asked to "commit the CIP" must not tick Accepted.

### Locking a CIP number (amendment proposed 2026-12-23)

> Added after dogfooding: CIP-001B, CIP-001C to 001F were committed to the local default branch only, while a different CIP-001B was merged on the remote. See `coe/2026-12-23_cip-number-collision.md`.

A commit on the default branch locks a CIP number only once it reaches the shared remote. Until then, any other session or clone can take the same number.

1. **Choose the number against the remote.** Before creating a CIP, fetch, then take the next number free on both the local default branch and `origin/<default>` (and any remote-tracking CIP branches already fetched).
2. **Ask to push straight away.** After committing a Proposed CIP (or an acceptance commit), the agent asks the human whether to push the default branch now. Pushing remains an outward action that needs the human's say-so (REQ-0013); the agent only asks.
3. **If a collision happens anyway**, the CIP that reached the remote first keeps the number; the other is renumbered to the next free number, with a one-line note under its title giving the old number, and its `branch`, worktree and backlog references updated. Integrate by merge, as for any other default-branch change.

### Backlog location

| Situation | Where backlog tasks live |
|---|---|
| CIP accepted and implementation starting now | Work branch, created after the fork |
| CIP accepted but work deferred | Default branch, so the plan is recorded; moved into the work branch's lifecycle when work starts |
| Standalone task (bug, chore) with no CIP work branch | Default branch, committed before the fix begins |

When deferred tasks already on the default branch are picked up, the work branch inherits them at fork time. Subsequent status updates on those tasks happen on the work branch, under the same freeze rule as the CIP.

CIP-0019 coverage must accept tasks found on either the current checkout or the declared branch.

### Worktrees and session hygiene

A git worktree is the **recommended** checkout for an accepted CIP: it isolates the CIP's files from the default-branch checkout, so several CIPs (and the maintainer's own default-branch edits) can proceed in parallel without switching branches under each other.

Suggested location: a sibling directory named after the branch (for example `../<repo>-cip001C` or `<repo>/worktrees/cip001C-…`). The location is a project choice; VibeSafe only requires that the checkout is on the declared `branch`.

**Session start** (before touching a CIP):

1. Confirm the default branch is up to date with its remote (`git fetch`, then compare).
2. Confirm the working tree is clean, or that uncommitted changes are understood and preserved — never discard or overwrite them to "get clean". Stashes are restored from the stash, not rewritten from memory.
3. If the CIP declares `branch`, switch to it or its worktree, and merge the default branch in if it has moved.
4. When the work spans repositories (for example a library and the project that uses it), confirm each local repository is on its expected branch and up to date.
5. A fresh worktree does not contain gitignored install artifacts (`.venv-vibesafe`, runtime copies under `scripts/` and `tenets/`). Set them up — run the installer in the worktree, or link the main checkout's venv — rather than bypassing hooks. After merging the default branch, refresh runtime copies whose templates changed. *(Amendment proposed 2026-12-23, from dogfooding.)*

**Session end** (when the maintainer pauses or the CIP merges):

1. Everything intended is committed; anything outward-facing (push, PR) only if asked.
2. The default-branch checkout is back on the default branch.
3. Worktrees whose branches have merged are removed (`git worktree remove`, `git worktree prune`) and merged branches deleted, after confirming nothing unmerged remains.

### Default branch versus PR

| Change | Route to the default branch |
|---|---|
| Proposed CIP, acceptance commit, requirements, CoEs, deferred or standalone backlog tasks | Direct commit (locks numbering and record) |
| Implementation code, tests, CIP living updates from the work branch | PR from the work branch |
| Releases | PR (or release branch), never a direct push |

Pushing and opening PRs remain outward actions that need the human's explicit request (REQ-0013, CIP-001D).

### Default-branch freeze: allowed exceptions

After the acceptance commit, do not edit that CIP file on the default branch until the work branch merges, except to:

- Mark **Rejected** or **Deferred** without merging the work
- Set `blocked_by` or `superseded_by`
- Correct a wrong `branch` name
- Renumber the CIP after a number collision (see "Locking a CIP number"; amendment proposed 2026-12-23)

Those edits are landmark maintenance, not living implementation notes.

### Integrate from default: merge, not rebase

**Default policy**: `git merge <default-branch>` into the CIP work branch.

**When to merge**:

- At session start, if the default branch has moved since this branch last integrated
- Before opening or updating a PR
- When overlapping files have likely changed on the default branch

**When not to merge**:

- Mid-uncommitted work
- Continuously / on a timer
- As a way to "clean up" someone else's uncommitted state

**Rebase**: Only if the CIP's human author explicitly asks. Never the default for agents. Never force-push as part of the default policy.

**Why merge rather than rebase**: Concurrent agents and worktrees share history. Rebase rewrites commits, requires force-push, and loses the other session's view of the branch. Merge preserves history and matches how this repository already lands CIP work (PR merge commits).

### Concurrent sessions

- **Different CIPs**: Parallel by default — each has (or may have) its own work branch.
- **Same CIP**: One primary agent/human session on that branch unless the human author coordinates. Two uncoordinated agents on the same CIP branch reintroduce the collision this CIP exists to prevent.
- **Worktrees**: A worktree of the CIP branch is a valid checkout. The rule is "be on the CIP branch," not "be in a particular directory."

### `whats-next` behaviour

**Prerequisite — In Progress bucket.** `scan_cips` in `scripts/whats_next.py` currently buckets only proposed / accepted / implemented / closed. CIPs with status `In Progress` (also `Rejected` and `Deferred`) are dropped from the CIP list, while next-steps already consult `by_status['in_progress']`. That is [`backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md`](../backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md). Phase 0 of this CIP fixes the In Progress (and Rejected/Deferred) buckets so branch-aware status is visible.

**Display**: Next to each Accepted or In Progress CIP, show `branch` when present, for example:

```
CIP-001C: CIP-Owned Work Branches  [Accepted]  branch: cip001C-cip-owned-work-branches
```

**Next steps**:

- If the current checkout is not the CIP's `branch`, recommend switching to it or creating a worktree of it before implementing that CIP.
- If the current checkout *is* the default branch and Accepted CIPs declare work branches, note that living work is on those branches (the default-branch CIP is the landmark).
- Do not auto-checkout. VibeSafe informs; the human (or an explicit agent command) decides.

**Optional local peek (v1, if cheap)**: If the named branch exists locally, `whats-next` may read that CIP's status from it for a one-line "live status on branch" hint. If the branch is absent locally, skip with no error — the declared name is still shown. Do not fetch remotes as a side effect of `whats-next`.

**Git section**: Continue to show the current branch. Add nothing that requires network.

### CIP-0019 coverage check

`check_cip_backlog_coverage` today warns when an Accepted or In Progress CIP has no backlog task with a matching `related_cips` on the *current checkout*. After this CIP:

- If the CIP has `branch` set and the current checkout is **not** that branch, **do not** warn that tasks are missing here. Emit an **informational** note that tasks are expected on `branch`.
- If the named branch exists locally, the check **may** evaluate coverage against that branch's tree (for example `git show {branch}:backlog/...` or a worktree). If the branch is absent, skip — do not fail.
- If `branch` is unset, keep today's behaviour (coverage on the current checkout).

Severity stays a warning/info, not a hard error, matching CIP-0019 and REQ-0006.

### Agent prompts

Canonical sources only (CIP-0016 / CoE on missing agent-prompt integration):

- [`templates/prompts/context-specific/cip.md`](../templates/prompts/context-specific/cip.md) — lifecycle, freeze, `branch` field, backlog-on-branch, merge-from-default, one primary session per CIP branch, natural breakpoint after acceptance: create the work branch before creating backlog tasks.
- [`templates/prompts/always-apply/vibesafe_general.md`](../templates/prompts/always-apply/vibesafe_general.md) — before making changes, if the CIP in scope declares `branch`, check out that branch (worktree OK); do not implement CIP work on the default branch; merge default into the work branch when default has moved, do not rebase unless the author asks.

Do **not** hand-edit generated `.cursor/rules/*.mdc`, `CLAUDE.md`, `AGENTS.md`, or `.github/copilot-instructions.md`. Install/generation remains the path.

### Templates

- [`cip/cip_template.md`](cip_template.md) and [`templates/cip/cip_template.md`](../templates/cip/cip_template.md): commented optional `branch:` field.
- Prompt "Using CIPs in Code Creation" section: after acceptance, create the work branch, then create backlog tasks on that branch; update the CIP on the work branch only.

### Tenet tensions and resolutions

- **User autonomy / simplicity vs a branch rule** — Optional field, advisory warnings, no hard failure. Resolution already used in CIP-001A / REQ-0011.
- **Human authorship vs agent speed** — Branch is a location, not an owner. Author stays a single human. Accepting the CIP and creating the branch remain human breakpoints.
- **Context restoration vs extra tooling** — `whats-next` on the default branch shows the landmark plus `branch`. No extra command.
- **CIP-0019 vs backlog-on-branch** — Coverage follows the declared branch rather than assuming the current checkout is the whole truth.

### Alternatives considered

1. **Derive branch only from naming convention, no frontmatter** — Zero schema change, but `whats-next` on the default branch cannot know which in-flight CIPs have branches unless it lists every local branch. Rejected: the landmark must be on the CIP itself.
2. **Required `branch` at Accepted** — Stronger isolation, fights user autonomy and existing Accepted CIPs. Rejected for v1; advisory warning instead.
3. **Rebase onto default as the default integration** — Cleaner history, unsafe with shared branches, worktrees, and agents. Rejected as default; available if the author asks.
4. **Backlog stubs on the default branch** — Would keep CIP-0019 quiet without validator changes, but duplicates files and invites default-branch edits. Rejected; adjust the check instead.
5. **Second snapshot file (`cipXXXX-accepted.md`)** — Explicit freeze artifact, duplicates the CIP, drifts. Rejected; git history on the default branch is enough.
6. **Worktrees as a first-class VibeSafe object** — Provisioning and tracking worktrees in VibeSafe tooling is out of scope. v1: a worktree is the recommended checkout of the CIP branch, and the prompts describe session-start and session-end hygiene; tooling does not create or remove worktrees.

## Implementation Plan

1. **Phase 0 — `whats-next` CIP status buckets (prerequisite)**
   - Populate `in_progress`, `rejected`, and `deferred` in `scan_cips`
   - Show those buckets in CIP output and make next-steps consistent
   - Closes the gap described in `backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md`

2. **Phase 1 — Schema and validator (validation-led)**
   - Add `branch` to CIP `optional_fields`
   - Naming warning (`cip{id}-*`); Accepted/In Progress without `branch` advisory
   - Adjust `check_cip_backlog_coverage` for declared branches
   - Tests for the new warnings and the coverage skip/info path

3. **Phase 2 — Templates and agent prompts**
   - CIP templates: commented `branch:` field
   - Canonical CIP and general-git prompts: lifecycle, freeze, merge-from-default
   - Commit is not a status change; backlog location table; worktree session-start/session-end hygiene; default branch versus PR table
   - Do not hand-edit generated platform files

4. **Phase 3 — `whats-next` branch display and next-steps**
   - Show `branch` on Accepted/In Progress CIPs
   - Recommend switching/worktree when checkout ≠ declared branch
   - Optional local peek if the branch exists; never fetch as a side effect

5. **Phase 4 — Dogfood**
   - After this CIP is Accepted, follow its own lifecycle: freeze on default, work on `cip001C-cip-owned-work-branches`, backlog on that branch only

6. **Phase 5 — Number collision tripwire and push prompt** *(proposed 2026-12-23, from dogfooding)*
   - Validator: warn when a CIP id also exists in the already-fetched `origin/<default>` tree with a different title (no fetch; skipped when the ref is absent)
   - `whats-next`: when the local default branch has commits not on `origin/<default>` that add or accept CIPs, say that their numbers are not locked until pushed
   - Prompts: choose numbers against the remote; ask to push after Proposed and acceptance commits; collision procedure
   - Tests in a temporary repository with a fake `origin/main` ref

7. **Phase 6 — Worktree-friendly tooling** *(proposed 2026-12-23, from dogfooding)*
   - Pre-commit hook: before falling back to Poetry, use the main checkout's `.venv-vibesafe` (found via `git rev-parse --git-common-dir`)
   - Installer-generated `.gitignore`: ignore `.venv-vibesafe` without the trailing slash, so a symlinked venv in a worktree is ignored
   - Bats tests for both

## Backward Compatibility

- Fully additive and optional.
- CIPs without `branch` remain valid; CIP-0019 behaviour is unchanged for them.
- No install migration beyond normal template and system-file updates.
- Projects that never set `branch` see only the Phase 0 status-bucket fix (In Progress CIPs become visible — a behaviour fix, not a break).

## Testing Strategy

- Unit tests for `branch` naming (match / mismatch / absent / Accepted without branch).
- Coverage-check tests: missing tasks on current checkout with `branch` set → info, not "no tasks" warning; `branch` unset → today's warning; local branch present → optional coverage against that tree.
- `whats-next` tests: In Progress CIPs appear; `branch` is rendered; next-step to switch when on the default branch.
- No live network. Git interactions mocked or run in a temporary repo fixture.
- Manual dogfood on VibeSafe itself in Phase 4.
- Phase 5: collision warning with a fake `origin/main` ref holding a same-id, different-title CIP; no warning when titles match or the ref is absent; no network calls.
- Phase 6: hook uses the common-dir venv in a worktree with no local venv; generated `.gitignore` ignores a symlinked `.venv-vibesafe`.

## Related Requirements

- [REQ-0012](../requirements/req0012_concurrent-cip-work-branches.md) — Concurrent CIP work without silent collision
- [REQ-0005](../requirements/req0005_project-summary-tool.md) — Clear understanding of project status
- [REQ-0006](../requirements/req0006_process-conformance-validation.md) — Process checks remain accurate

Specifically, this CIP implements:

- Discoverable CIP work location in metadata, encouraged not required
- Default-branch landmark plus living work on the declared branch
- Status and coverage checks that do not assume the current checkout is the whole project
- Single human author; agents do not own the branch

## Implementation Status

- [x] Design documented (this CIP, Proposed)
- [x] Phase 0: `whats-next` In Progress / Rejected / Deferred buckets
- [x] Phase 1: Validator `branch` field + CIP-0019 coverage adjustment
- [x] Phase 2: Templates and agent prompts
- [x] Phase 3: `whats-next` branch display and next-steps
- [ ] Phase 4: Dogfood on VibeSafe itself after acceptance
- [ ] Phase 5: Number collision tripwire and push prompt (proposed amendment, awaiting approval)
- [ ] Phase 6: Worktree-friendly hook fallback and `.gitignore` entry (proposed amendment, awaiting approval)

Backlog tasks for these phases live on the work branch: `backlog/*/2026-12-23_cip001C-phase{0..6}-*.md`.

## References

- REQ-0012, REQ-0005, REQ-0006, REQ-0010
- CIP-000A (`whats-next`), CIP-0019 (coverage check), CIP-001A (optional frontmatter + graceful degradation)
- CIP-0016 / CoE 2026-10-04: agent-prompt integration via canonical templates, not hand-edited generated files
- Existing naming convention: `templates/prompts/context-specific/cip.md` § Branch Naming
- Related bug: `backlog/bugs/2026-06-21_whats-next-missing-in-progress-cip-status.md`
- CoE `2026-12-23_recurring-agent-corrections`: backlog location, worktree hygiene, main vs PR, and commit-is-not-status sections added from recurring maintainer corrections
- REQ-0013 (outward-facing actions), CIP-001D (agent conduct in version control)
