---
created: '2026-01-03'
id: '0005'
last_updated: '2026-12-24'
priority: High
related_tenets:
  - effortless-context-restoration
  - simplicity-of-use
stakeholders:
- developers
- project-managers
- ai-assistants
status: Validated
tags:
- visibility
- status
- understanding
- context
title: Clear Understanding of Project Status
---

# Requirement 0005: Clear Understanding of Project Status

## Description

Users and LLMs should be able to quickly understand the current state of a project across all VibeSafe components: requirements, tenets, CIPs, and backlog. This understanding should be accessible in a single view without manually checking multiple directories.

The system should provide both quick status checks (what's happening now?) and deeper analysis (what should I do next?). Status should include not just current work, but also the health of requirements (any unaddressed?), tenets (any need review?), and relationships (are requirements linked to implementation?).

Intelligent recommendations based on project state would help users prioritize work and identify issues before they become problems.

## Acceptance Criteria

- [x] Single command provides comprehensive project status
- [x] Status covers all components (requirements, tenets, CIPs, backlog, git)
- [x] Requirements status is visible (count by status, age, coverage)
- [x] Tenet health is visible (review status, conflicts, usage)
- [x] Relationships are validated (requirements → CIPs → backlog)
- [x] Recommendations suggest next actions based on project state
- [x] Quick status available without detailed analysis
- [x] Tool is fast (< 2 seconds for typical project)
- [x] Output is readable by both humans and AI assistants

## Notes

**User Experience Goal**:
- "What should I work on next?" → Run one command → See prioritized recommendations
- "Are all requirements addressed?" → See at a glance
- "Do any tenets need review?" → Visible in summary
- "What's blocking progress?" → Identified automatically

**Status Dimensions**:
- **Requirements**: How many? What status? Any stalled?
- **Tenets**: How many? Need review? Conflicts detected?
- **CIPs**: Current status of designs
- **Backlog**: Active work items
- **Relationships**: Are requirements connected to implementation?

**Quick vs Deep**:
- Quick: Current work (what's next?)
- Deep: Full analysis (where are we? what's next? any issues?)

**Validation (2026-12-24, CIP-0011)**: Validated, with these limits:
- *Speed*: a local run takes about 0.85 s, but a default run with GitHub enrichment (CIP-001A) took 6.3-6.5 s on VibeSafe's own repository, because lookups are network calls cached for one run only. `--no-github` restores the local timing.
- *Quick status*: `--quiet` shows only next steps, but on VibeSafe that is still about 23 lines.
- *Coverage*: a requirement listed by any CIP counts as addressed, including Closed CIPs, so a Ready requirement left behind by a closed CIP is not flagged (backlog task `2026-12-24_closed-cip-requirement-coverage`).
- *Tenet usage* has the same limit as REQ-0004: only requirement citations are counted.