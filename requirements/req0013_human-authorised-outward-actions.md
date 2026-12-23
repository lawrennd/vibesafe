---
id: "0013"
title: "Human Authorisation for Outward-Facing Agent Actions"
status: "Proposed"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
related_tenets:
  - human-authorship
  - user-autonomy
  - shared-information-landmarks
stakeholders:
  - developers
  - project-maintainers
  - ai-assistants
tags:
  - agents
  - git
  - github
  - scope
---

# REQ-0013: Human Authorisation for Outward-Facing Agent Actions

> **Remember**: Requirements describe **WHAT** should be true (outcomes), not HOW to achieve it.

## Description

AI assistants working in a VibeSafe project take actions whose effects reach beyond the local working tree: pushing commits, opening/closing/commenting on pull requests and issues, merging, publishing releases. Those actions should only happen when a human has explicitly asked for them in the current context. An assistant asked to "commit" has not been asked to push; one asked to "check a PR's status" has not been asked to comment on it.

Assistants should also stay inside the scope they were given. If the request is to draft a CIP, code is not written; if the request is to edit configuration files, data and source files are not touched. Generated or private material (notebook outputs, rendered media, exam answers, personal records) is not committed unless the human asks.

Where the outward action is a change landing on the default branch, the route should match its kind: planning documents (CIPs, backlog tasks, requirements, CoEs) may be committed directly so their numbering and record are locked; code and releases go through a reviewable PR.

Committing a planning document never changes its status. Moving a CIP or requirement from Proposed to Accepted/Ready is a separate, explicit human decision.

**Why this matters**: Human authorship means the human decides what enters shared history and what is said publicly in their name. User autonomy means the human sets the scope. Shared landmarks are only trustworthy if they change when a human intends them to.

**Who benefits**: Maintainers who delegate work to agents without having to watch every command; collaborators who read PRs, issues and history and need them to reflect human intent.

## Acceptance Criteria

- [ ] Assistants push, merge, open/close/comment on PRs or issues, or publish releases only when explicitly asked in the current context
- [ ] Assistants do not modify files outside the requested scope; when a change outside scope looks necessary, they ask or record it as a backlog item
- [ ] Generated artefacts and private material are not committed unless explicitly requested
- [ ] Code and releases reach the default branch through a PR; planning documents may be committed directly
- [ ] Committing a CIP, requirement or backlog task does not change its status; status changes are explicit human decisions
- [ ] These expectations are stated in the agent context every supported assistant platform receives

## Notes (Optional)

**Out of scope**: Enforcing these rules via host-side permissions (branch protection, token scopes). Projects may add those, but this requirement is about assistant behaviour and VibeSafe guidance.

**Relationship to other requirements**: Complements REQ-0010 (who is credited) and REQ-0012 (where in-flight CIP work lives).

## References

- **Related Tenets**: human-authorship, user-autonomy, shared-information-landmarks
- **Origin**: CoE `2026-12-23_recurring-agent-corrections`

## Progress Updates

### 2026-12-23
Requirement created at Proposed status from CoE `2026-12-23_recurring-agent-corrections`.
