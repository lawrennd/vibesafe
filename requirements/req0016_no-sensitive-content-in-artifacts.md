---
id: "0016"
title: "No Secrets or Personal Information in VibeSafe Artifacts"
status: "Proposed"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
related_tenets:
  - human-authorship
  - shared-information-landmarks
stakeholders:
  - developers
  - project-maintainers
  - ai-assistants
  - people-referenced-in-projects
tags:
  - privacy
  - security
  - agents
---

# REQ-0016: No Secrets or Personal Information in VibeSafe Artifacts

> **Remember**: Requirements describe **WHAT** should be true (outcomes), not HOW to achieve it.

## Description

CIPs, backlog tasks, requirements and CoEs are committed to the default branch, often of a public repository, and are read by many people and assistants. They should not contain secrets (API keys, tokens, passwords, private URLs with credentials) or personal information about identifiable people (names in sensitive contexts, contact details, financial, health or assessment details). When an incident involved a secret or personal data, the record describes it without reproducing it. When a scenario needs a person, a generic persona is used.

Accountability metadata (`author`, `owner`) and deliberate contributor credit are not personal information in this sense; they are required by REQ-0010.

**Why this matters**: Planning documents are shared landmarks; anything placed in them is effectively published and very hard to remove from history.

**Who benefits**: People referenced in project work; maintainers exposed to leaks; downstream users of public repositories.

## Acceptance Criteria

- [ ] Assistants do not write secrets or personal information into CIPs, backlog tasks, requirements, or CoEs
- [ ] Incident records describe leaked secrets or personal data without reproducing them
- [ ] Generic personas replace real individuals in scenarios and examples
- [ ] Likely secrets and contact details in planning files are flagged by project validation before they are committed or pushed
- [ ] Validation flags are advisory and allow intentional exceptions (for example a project's public contact address)

## Notes (Optional)

**Out of scope**: Scanning source code and data files (general secret scanning tools already do this); rewriting git history after a leak.

## References

- **Related Tenets**: human-authorship, shared-information-landmarks
- **Origin**: CoE `2026-12-23_recurring-agent-corrections`

## Progress Updates

### 2026-12-23
Requirement created at Proposed status from CoE `2026-12-23_recurring-agent-corrections`.
