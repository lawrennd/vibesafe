---
created: '2026-01-03'
id: '0004'
last_updated: '2026-12-24'
priority: Medium
related_tenets:
- documentation-as-code
- shared-information-landmarks
- simplicity-of-use
stakeholders:
- project-teams
- maintainers
status: Validated
tags:
- tenets
- sustainability
- relevance
- maintenance
title: Sustainable and Relevant Tenets
---

# Requirement 0004: Sustainable and Relevant Tenets

## Description

Tenets should remain relevant and aligned with actual project practices throughout the project lifecycle. They should be living documents that evolve with the project, not static rules that drift from reality.

The system should support periodic review to ensure tenets still reflect project values. When projects deviate from a tenet, there should be a way to learn from that (maybe the tenet needs updating, or maybe the decision needs reconsidering). Conflicts between tenets should be identifiable so they can be resolved.

Tenets should have clear review cycles, usage tracking (which tenets actually inform decisions?), and lifecycle management (active, under review, archived).

## Acceptance Criteria

- [x] Tenets have defined review cycles and last-reviewed dates
- [x] Process exists for reviewing tenet relevance periodically
- [x] Tenets can be updated or archived when no longer relevant
- [x] Conflicts between tenets are detectable
- [x] Usage tracking shows which tenets inform actual decisions
- [x] Deviations from tenets can be documented and learned from
- [x] Tenet lifecycle is clear (active, under review, archived)
- [x] Review process is lightweight (10-15 minutes per review)

## Notes

**Building on CIP-0004**: This requirement builds on the basic tenet system implemented in CIP-0004. CIP-0004 provided the foundational structure (templates, documentation, VibeSafe's own tenets, combine_tenets.py). This requirement adds lifecycle management and sustainability features.

**Sustainability Principle**: Tenets should evolve with the project, not become stale dogma.

**Review Triggers**:
- Scheduled (quarterly, annual based on frequency)
- Deviation detected (project consistently violates a tenet)
- Conflict detected (two tenets suggest opposite decisions)
- Low usage (tenet never referenced in decisions)

**Learning from Deviations**:
When we violate a tenet, document:
- What decision was made
- Why we deviated
- Was it justified (tenet needs update) or mistake (recommit to tenet)?

This creates feedback loop for tenet improvement.

**Validation (2026-12-24, CIP-0011)**: Validated, with three criteria only partly met:
- *Conflicts* are detected only when declared in `conflicts_with`; undeclared conflicts are not found.
- *Usage tracking* counts only `related_tenets` citations in requirements, not tenet mentions in CIPs, and several requirements still cite no tenets.
- *Deviations* are covered by a review checklist question; there is no field or log for recording them as they happen.

The 10-15 minute review time is the design target, not a measured figure.