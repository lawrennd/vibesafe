---
id: "0012"
title: "Concurrent CIP Work Without Silent Collision"
status: "Proposed"
priority: "High"
created: "2026-10-28"
last_updated: "2026-10-28"
related_tenets:
  - human-authorship
  - effortless-context-restoration
  - shared-information-landmarks
  - user-autonomy
  - simplicity-of-use
stakeholders:
  - developers
  - project-maintainers
  - ai-assistants
tags:
  - concurrency
  - git
  - cip
  - agents
  - visibility
---

# REQ-0012: Concurrent CIP Work Without Silent Collision

> **Remember**: Requirements describe **WHAT** should be true (outcomes), not HOW to achieve it.

## Description

When more than one human or AI agent works in the same VibeSafe repository, in-flight CIP work should be isolable so concurrent sessions do not silently overwrite each other's CIP updates, backlog tasks, or implementation. Each unit of CIP work that is in flight should have a discoverable work location, and that location should be visible from ordinary project status without requiring the reader to already be on the work branch.

The default-branch copy of an accepted CIP should remain a stable landmark of what was envisaged at acceptance. Living updates to that CIP (status, implementation notes, design refinements) should not have to compete with other default-branch work on the same file. Using a dedicated work location is encouraged, not mandatory: projects that do not opt in keep today's behaviour.

Accountability stays single-threaded. An agent session is not an owner. The human author of the CIP remains the person who accepts the design, coordinates concurrent sessions on the same CIP, and is accountable for what merges.

**Why this matters**: Human authorship requires a named person behind each CIP even when agents draft and implement. Effortless context restoration requires answering "where is this work happening?" without reconstructing git folklore. Shared landmarks require the accepted CIP on the default branch to be a reliable pointer, not a document two agents edit at once. User autonomy and simplicity forbid making branch workflow a hard prerequisite for using CIPs.

**Who benefits**: Maintainers running several agents or contributors in one repo; humans returning to a project who need to know which CIP work is in flight and where; AI assistants that must choose a checkout before editing.

## Acceptance Criteria

- [ ] Two in-flight CIPs can proceed in the same repository without their living CIP updates, backlog tasks, or implementation having to share one checkout
- [ ] An accepted or in-progress CIP can declare a work location in machine-readable metadata so humans and assistants can discover it
- [ ] Project status on the default branch still shows that such a CIP is in flight, including where the living work lives
- [ ] Declaring a work location is encouraged for accepted CIPs and is not required for VibeSafe to function
- [ ] Existing CIPs that do not declare a work location remain valid
- [ ] Responsibility for each CIP remains a single named human; agents do not become authors or owners
- [ ] Process checks that assume backlog tasks live on the current checkout do not falsely report an accepted CIP as uncovered when its tasks live at the declared work location
- [ ] Status output remains readable by both humans and AI assistants

## Notes (Optional)

**Out of scope for this requirement**:
- Automatic locking, worktree provisioning, or agent orchestration
- Requiring a dedicated work location for Proposed CIPs
- Bidirectional status sync with GitHub or other hosts
- Allowing multiple primary human authors on one CIP

**Relationship to other requirements**:
- Extends REQ-0005: project status must include *where* in-flight CIP work is happening, not only CIP status on the current checkout
- Complements REQ-0010: the work location is a landmark; the author remains the accountable human
- Complements REQ-0006: process checks must remain accurate when work is split across the default branch and a CIP work location

## References

- **Related Tenets**: human-authorship, effortless-context-restoration, shared-information-landmarks, user-autonomy, simplicity-of-use
- **Related**: REQ-0005 (Clear Understanding of Project Status); REQ-0006 (Automated Process Conformance Validation); REQ-0010 (Human Authorship Attribution)

## Progress Updates

### 2026-10-28
Requirement created at Proposed status from design discussion of CIP-owned work branches for concurrent agentic coding.
