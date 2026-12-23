---
id: "2026-12-23_recurring-agent-corrections"
title: "Recurring agent corrections not captured in VibeSafe prompts"
class: 1
owner: "Neil Lawrence"
status: "Analysed"
created: "2026-12-23"
last_updated: "2026-12-23"
incident_date: "2026-12-23"
spawned_cips: ["001C", "001D", "001E", "001F", "0020"]
spawned_backlog: []
spawned_requirements: ["0010", "0013", "0014", "0015", "0016"]
tags:
  - coe
  - agents
  - prompts
  - git
  - governance
---

# CoE: Recurring agent corrections not captured in VibeSafe prompts

> **Correction of Error** (CIP-0016). CoEs are orthogonal to the WHY→WHAT→HOW→DO
> hierarchy. They examine where the hierarchy broke and produce items at the appropriate
> level to fix it. The CoE itself does not implement fixes — it produces outputs (CIPs,
> backlog tasks, requirements, tripwires) that are implemented separately.
>
> Blameless: focus on process, tooling, and design — not people.

## Summary

Across roughly 2,000 agent sessions in about 100 VibeSafe-managed repositories during 2026, the maintainer repeatedly corrected AI assistants on the same workflow rules: where CIPs and backlogs are committed, when code needs a PR, who may be credited in git history, whether a backlog must exist before a fix, whether tests may be weakened, and whether personal information may appear in committed planning documents. None of these rules is stated in VibeSafe's canonical agent prompts, so every new session starts without them and the maintainer has to restate them. A review of the session history on 2026-12-23 identified about a dozen recurring patterns. Two of them (CIP on main to lock numbering; implementation on a CIP work branch or worktree) are already designed in CIP-001C. The rest are now captured as requirements REQ-0013 to REQ-0016, an extension of REQ-0010, an update to CIP-001C, and four new Proposed CIPs (001D to 0020). Recurrence is prevented once those CIPs land their rules in the canonical prompts and their tripwires in the validator.

## Severity

**Class**: 1

**Blast radius**: The maintainer's workflow across every VibeSafe-managed repository. Several corrections touched externally visible state (pushes to main that should have been PRs, merges with poor patch coverage, personal information drafted into committed CIPs), so this sits at the top of Class 1 and would be Class 2 if any of those had reached users unnoticed.

## Impact

- Maintainer time spent restating the same rules in new sessions, often after the agent had already acted.
- Rework: retrospective backlogs, reverted commits, restored data files, PRs re-cut after direct pushes to main.
- Risk exposure: AI co-author credit nearly entering commit history; secrets and personal details drafted into CIPs and backlogs destined for public repositories; tests "fixed" by loosening tolerances.
- Duration: throughout 2026, continuing until the prompts change.

## Timeline

- 2026 (many sessions) — Maintainer corrections recur across projects (GPc, GPy, lynguine, referia, lamd, ods, papersite, course repositories).
- 2026-10-28 — CIP-001C (drafted as 001B, renumbered 2026-12-23 after a number collision) drafted for CIP-owned work branches, capturing the "CIP on main, work on a branch" pattern.
- 2026-12-23 — Session history reviewed; about 230 short corrective messages extracted and grouped into recurring patterns; this CoE written.

## Evidence / metrics

Representative corrections, paraphrased and anonymised:

| Pattern | Typical correction |
|---|---|
| AI attribution | "Never allow agents to be credited with PRs or commits." "Don't apply that patch with the assistant as author." |
| Contributor credit | "Shouldn't we credit the contributor on the backlog rather than the maintainer?" |
| Backlog first | "Never do that. Always backlog first." "Had you written the backlog first?" "CoE and backlog the bug first." |
| PR vs main | "Why push to main, shouldn't we cut this release as a PR?" "Shouldn't this have been done via a PR?" |
| CIP/backlog on main | "The CIPs should be committed to main before work starts on the worktree." "That backlog should be committed to main." |
| Commit is not status | "Leave them as Proposed, but make sure they are committed to main." "Commit, but don't accept yet." |
| Session hygiene | "Make sure we're on latest main and merged first." "Back to main, tidy the dead worktrees." |
| Outward actions | "Don't submit the PR yet." "Don't comment on the PR, just tell me." "Wait, don't commit that." |
| Test integrity | "Did you just fudge the tolerance to get the test to pass? Don't." "Patch coverage was terrible, why did you merge it?" |
| Sensitive content | "Make sure the CIP doesn't include the keys that caused the problem." "Convert to a generic persona." |
| Scope | "I didn't want you touching data or code files." "Don't write code, just create the CIP." |
| Owning repo | "We shouldn't repair this from here; raise a backlog in the upstream library." |
| Extend, don't duplicate | "Extend the existing CIP, don't open a parallel one." "It's just a correction of the existing CIP." |

## What happened

AI assistants in VibeSafe-managed repositories repeatedly took workflow actions the maintainer had to correct. The rules being enforced existed only in the maintainer's head and in scattered past sessions, not in VibeSafe's canonical prompts or validator.

## Incident questions

### Detection

1. **When did you learn there was impact?**
   - Each time, at the point of correction within a session; the pattern-level impact was recognised on 2026-12-23.
2. **How did you learn there was impact?**
   - Human review during sessions. No validator or `whats-next` check flagged any of these.
3. **How can we reduce the time-to-detect in half?**
   - Validator tripwires for the mechanically checkable cases (AI co-author trailers, secrets/personal information in planning files, code commits with no backlog). Periodic review of session corrections as a CoE input.

### Diagnosis

4. **What was the underlying cause of the impact?**
   - The rules were never written down at the WHAT (requirements) or HOW (CIP and prompt) level, so assistants had no way to know them.
5. **Was an internal activity underway during the incident?**
   - Ordinary CIP and backlog work, increasingly run by several concurrent agents per repository.
6. **How can we reduce the time-to-diagnose in half?**
   - Keep a CoE for recurring corrections, so a repeated instruction is treated as a missing rule rather than a one-off.

### Mitigation

7. **When did impact return to pre-incident levels (or when will it)?**
   - When CIPs 001C to 0020 are implemented and the regenerated prompts are installed in each project.
8. **How does the owner know the system/process is properly restored?**
   - The listed corrections stop recurring in new sessions; validator tripwires run clean.
9. **How did you determine where and how to mitigate?**
   - By grouping the corrections and mapping each to the missing level of the hierarchy (requirement, CIP, prompt rule, tripwire).
10. **How can we reduce the time-to-mitigate in half?**
    - Land prompt rules first (cheap, immediate effect), then tripwires.

## 5 Whys

1. **Why** did the maintainer keep correcting agents on the same rules?
   - Because each new agent session started without those rules.
2. **Why** did sessions start without them?
   - Because the canonical prompts in `templates/prompts/` do not state them.
3. **Why** do the prompts not state them?
   - Because no requirement or CIP ever asked for them; they grew up as personal practice across many repositories.
4. **Why** did personal practice never become a requirement?
   - Because corrections were handled in the moment, and VibeSafe had no route from "repeated correction" to "missing rule" until the CoE process (CIP-0016) existed.
5. **Why** was that gap invisible?
   - Because nothing measures recurring corrections; each looked like a one-off slip rather than a missing piece of the hierarchy.

**Root cause(s)**: Workflow rules the maintainer enforces were never captured as requirements or CIPs, so they never reached agent prompts or validation. With several agents running per repository, the cost of that gap compounds.

## Traceability artifacts missing or incorrect

- [ ] Missing tenet (WHY) — existing tenets (human-authorship, validation-led-development, documentation-as-code) already cover the principles
- [x] Missing requirement (WHAT) — agent authorisation for outward actions, backlog-first traceability, test integrity, sensitive content; git/GitHub attribution missing from REQ-0010
- [x] Missing CIP (HOW) — no design for these rules; CIP-001C incomplete on backlog location and session hygiene
- [ ] Missing backlog task (DO) — not yet; tasks follow acceptance of each CIP
- [ ] Incorrect/forbidden link direction
- [x] Template/runtime drift — canonical prompts lag the maintainer's actual practice
- [ ] Other

## Follow-up outputs

### CIPs

- [x] Update CIP-001C: backlog location, worktree session hygiene, main vs PR, commit is not a status change — owner: Neil Lawrence — `cip/cip001C.md`
- [x] Agent conduct in version control — owner: Neil Lawrence — `cip/cip001D.md`
- [x] Backlog-first changes and routing to the owning repo — owner: Neil Lawrence — `cip/cip001E.md`
- [x] Test integrity and coverage gates — owner: Neil Lawrence — `cip/cip001F.md`
- [x] Sensitive-content guard — owner: Neil Lawrence — `cip/cip0020.md`

### Requirements

- [x] Extend human authorship attribution to git and GitHub — owner: Neil Lawrence — `requirements/req0010_human-authorship-attribution.md`
- [x] Human authorisation for outward-facing agent actions — owner: Neil Lawrence — `requirements/req0013_human-authorised-outward-actions.md`
- [x] Changes traceable to prior planning in the owning repository — owner: Neil Lawrence — `requirements/req0014_backlog-first-traceability.md`
- [x] Test integrity — owner: Neil Lawrence — `requirements/req0015_test-integrity.md`
- [x] No secrets or personal information in VibeSafe artifacts — owner: Neil Lawrence — `requirements/req0016_no-sensitive-content-in-artifacts.md`

### Validation tripwires

- [ ] AI co-author trailer check (CIP-001D) — owner: Neil Lawrence — commit-msg hook / validator
- [ ] Secret and personal-information scan of planning files (CIP-0020) — owner: Neil Lawrence — `validate_vibesafe_structure.py`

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
- [ ] CoE status updated to Closed once outputs are implemented
