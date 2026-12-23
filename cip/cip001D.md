---
author: "Neil Lawrence"
created: "2026-12-23"
id: "001D"
last_updated: "2026-12-23"
status: "Proposed"
compressed: false
related_requirements:
  - "0010"  # Human Authorship Attribution (extended to git/GitHub)
  - "0013"  # Human Authorisation for Outward-Facing Agent Actions
related_cips:
  - "0015"  # Human Authorship Enforcement
  - "001C"  # CIP-Owned Work Branches (main vs PR, session hygiene)
  - "0016"  # CoE process
tags:
  - agents
  - git
  - github
  - attribution
  - prompts
title: "Agent Conduct in Version Control and Collaboration"
---

# CIP-001D: Agent Conduct in Version Control and Collaboration

> **Note**: CIPs describe HOW to achieve requirements (WHAT).
> Use `related_requirements` to link to the requirements this CIP implements.

> **Compression Metadata**: The `compressed` field tracks whether this CIP's key decisions have been compressed into formal documentation. Set to `false` by default. After closing a CIP and updating formal documentation with its essential outcomes, set `compressed: true`.

## Status

- [x] Proposed - Initial idea documented (2026-12-23)
- [ ] Accepted - Approved, ready to start work
- [ ] In Progress - Actively being implemented
- [ ] Implemented - Work complete, awaiting verification
- [ ] Closed - Verified and complete
- [ ] Rejected - Will not be implemented
- [ ] Deferred - Postponed

## Summary

State in the canonical agent prompts how assistants behave in git and on the collaboration host: humans only are credited; outward-facing actions (push, PR, merge, comment, release) need an explicit request; changes stay within the requested scope; generated and private material is not committed. Back the attribution rule with an optional commit-msg tripwire that rejects AI co-author trailers, and a check on imported patches.

**Which requirements does this CIP address?** REQ-0010 (git/GitHub attribution criteria), REQ-0013 (outward actions, scope, commit is not status).

## Motivation

CoE `2026-12-23_recurring-agent-corrections` found the maintainer repeatedly correcting agents on:

- AI attribution: assistants or their tools adding themselves as co-authors, or patches drafted in one assistant being applied with that assistant as author.
- Unrequested outward actions: pushing when asked to commit, opening or closing PRs, commenting on PRs or issues when asked only for status.
- Scope creep: editing data or source files when asked to change configuration; writing code when asked for a CIP; committing notebooks, rendered media, exam drafts or private records.
- Voice: PR and issue text written as if from a separate persona rather than the maintainer.

REQ-0010 and CIP-0015 enforce human `author`/`owner` in frontmatter, but say nothing about git history or the collaboration host, which is where these corrections happened.

## Detailed Description

### Rules for the canonical prompt

Added to [`templates/prompts/always-apply/vibesafe_general.md`](../templates/prompts/always-apply/vibesafe_general.md) as a new section "Agent conduct in version control":

**Attribution**

- Never add AI assistants or tools as author, committer, or `Co-authored-by` in commits; never credit them in PR or issue text.
- When applying a patch or branch drafted by another assistant session, rewrite its author to the human who accepts it and strip AI trailers before committing.
- When adopting an external contributor's work, credit that person (commit author or trailer, backlog `owner`), not the maintainer.
- Text posted on the maintainer's behalf is written in their voice; a follow-up comment does not read like a different person.

**Outward-facing actions need an explicit request**

| Asked to… | Not implied |
|---|---|
| commit | push |
| push a branch | open a PR |
| check a PR or issue | comment on it, close it, or merge it |
| open a PR | merge it, or mark it ready if asked for a draft |
| prepare a release | tag or publish it |

If an outward action seems useful, ask.

**Scope**

- Touch only the files the request covers. If a fix elsewhere looks necessary, say so or record a backlog item (CIP-001E) instead of making it.
- "Draft the CIP" means no code; "update the config" means no data or source changes.
- Do not commit generated or private material — notebook outputs, rendered media, compiled documents, assessments and answers, personal records — unless asked. Suggest a `.gitignore` entry instead.
- "Don't commit that" holds until the human says otherwise.

**Status**

- Committing a CIP, requirement or backlog task does not change its status (CIP-001C).

### Tripwire: AI co-author trailers

An optional `commit-msg` hook script, `scripts/hooks/commit-msg-no-ai-credit`, installed only when the project opts in (for example `.vibesafe/hooks.yml: commit_msg_no_ai_credit: true`, or by documenting `git config core.hooksPath`). It rejects a commit whose message contains a `Co-authored-by:` or `Signed-off-by:` trailer, or author line, matching a configurable list of AI identities (default patterns for common assistant names and their noreply addresses).

The validator also gains an advisory `--check-git-attribution` mode that scans the last *N* commits (default 50) on the current branch for the same patterns and reports them. Advisory only: history is not rewritten automatically.

### Imported patches

Before `git am`/`git apply` of a patch from another assistant session, the prompt instructs the agent to read the `From:` header and trailers, and to commit with the human as author. The `--check-git-attribution` scan catches cases where this was missed.

### Tenet tensions

- **User autonomy vs prescription** — The hook is opt-in; the prompt rules are guidance. Projects that credit tools deliberately can disable the check.
- **Simplicity** — No new dependencies; the hook is a short shell script, and the validator scan uses `git log` via subprocess.

### Alternatives considered

1. **Server-side enforcement only (branch protection, PR checks)** — Host-specific and too late; rejected as the primary mechanism.
2. **Fold into CIP-0015** — CIP-0015 is Closed; reopening it would blur its record. Rejected.

## Implementation Plan

1. **Validation first**: tests for the trailer patterns (match and non-match), the hook script, and the `--check-git-attribution` scan on a temporary repository.
2. **Prompt section** in `vibesafe_general.md`; regenerate platform files through the installer.
3. **Hook script** and opt-in install path in `install-minimal.sh`.
4. **Validator mode** `--check-git-attribution`.
5. **Dogfood** on VibeSafe itself.

## Backward Compatibility

Additive. Hook and validator mode are opt-in or advisory; projects that do nothing see only new prompt guidance.

## Testing Strategy

- Unit tests for the identity patterns and trailer parsing.
- Hook tests in a temporary git repository (rejects AI trailer; accepts human trailer).
- Validator scan tests on fixture commits.
- No network access.

## Related Requirements

- [REQ-0010](../requirements/req0010_human-authorship-attribution.md) — git/GitHub attribution criteria
- [REQ-0013](../requirements/req0013_human-authorised-outward-actions.md) — outward actions, scope, commit is not status

## Implementation Status

- [ ] Tests for attribution patterns, hook, validator scan
- [ ] Prompt section "Agent conduct in version control"
- [ ] Opt-in commit-msg hook
- [ ] Validator `--check-git-attribution`
- [ ] Dogfood on VibeSafe

## References

- CoE `2026-12-23_recurring-agent-corrections`
- CIP-0015 (frontmatter authorship enforcement), CIP-001C (main vs PR, session hygiene)
