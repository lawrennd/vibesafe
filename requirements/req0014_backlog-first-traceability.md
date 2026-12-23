---
id: "0014"
title: "Changes Traceable to Prior Planning in the Owning Repository"
status: "Proposed"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
related_tenets:
  - documentation-as-code
  - shared-information-landmarks
  - effortless-context-restoration
stakeholders:
  - developers
  - project-maintainers
  - ai-assistants
tags:
  - backlog
  - traceability
  - coe
  - cross-repo
---

# REQ-0014: Changes Traceable to Prior Planning in the Owning Repository

> **Remember**: Requirements describe **WHAT** should be true (outcomes), not HOW to achieve it.

## Description

Every non-trivial change to code or behaviour should be traceable to a planning artifact (backlog task, CIP, or CoE) that existed *before* the change was made. For bugs, the defect is recorded before it is fixed, so the record says what was wrong as well as what was changed. When that ordering is missed, the gap is closed with a retrospective record rather than left undocumented.

The planning artifact lives in the repository that owns the faulty code. A problem observed in project A but caused by library B is recorded (and fixed) in B; A may reference it but does not patch around it silently.

New planning artifacts should not duplicate existing ones. When an existing CIP already covers the area, it is extended or corrected rather than paralleled by a new CIP. Requirements state outcomes only; a requirement that mixes an outcome with a method is split.

**Why this matters**: Documentation and implementation stay unified only if the plan precedes the code. Shared landmarks are only useful if there is one per concern, in the place a reader would look. Context restoration fails when the reason for a change lives in a different repository from the change.

**Who benefits**: Maintainers reconstructing why code changed; downstream projects relying on fixes landing upstream; assistants deciding where to record work.

## Acceptance Criteria

- [ ] Non-trivial code changes reference a backlog task, CIP, or CoE that predates the change
- [ ] Bug fixes have a recorded bug (backlog bug or CoE) created before the fix
- [ ] When a change was made without prior planning, a retrospective record is created and marked as such
- [ ] Problems caused by a dependency are recorded in the dependency's repository (backlog task or issue), not only worked around locally
- [ ] Before a new CIP is created, overlapping existing CIPs are identified, and extension is preferred when they cover the concern
- [ ] Assistants are told these expectations in their agent context

## Notes (Optional)

**Trivial changes** (typo fixes, formatting, comment edits) do not need a planning artifact. Projects decide where the line sits.

**Out of scope**: Automated cross-repository issue creation.

## References

- **Related Tenets**: documentation-as-code, shared-information-landmarks, effortless-context-restoration
- **Related**: REQ-0006 (process conformance validation), REQ-000D (CIPs as self-contained design documents)
- **Origin**: CoE `2026-12-23_recurring-agent-corrections`

## Progress Updates

### 2026-12-23
Requirement created at Proposed status from CoE `2026-12-23_recurring-agent-corrections`.
