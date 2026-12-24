---
id: "2026-12-24_closed-cip-requirement-coverage"
title: "Requirement coverage counts Closed CIPs as addressing Ready requirements"
status: "Proposed"
priority: "Medium"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "bugs"
related_cips: ["0011"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- bugs
- whats-next
- requirements
---

# Task: Closed CIPs should not hide Ready requirements

## Description

`requirement_coverage()` in `templates/scripts/whats_next.py` treats a requirement as addressed when any CIP lists it in `related_requirements`, whatever that CIP's status. When a CIP closes without moving a requirement on, the requirement stays Proposed or Ready but never appears as unaddressed.

This happened with CIP-0011: it lists REQ-0001, 0002, 0003, 0006 and 0007, closed on 2026-12-24, and all five are still Ready. `whats-next` reports only REQ-0009 as "Ready without a CIP".

## Acceptance Criteria

- [ ] A Proposed or Ready requirement listed only by Closed, Rejected or Deferred CIPs is reported, distinctly from one no CIP lists (for example "listed only by closed CIPs")
- [ ] Requirements listed by a Proposed, Accepted, In Progress or Implemented CIP still count as addressed
- [ ] Tests cover each case on a fixture project
- [ ] Template and runtime copies stay in sync

## Implementation Notes

Collect CIP statuses alongside `related_requirements` when building `covered`, using the existing status normalisation.

## Related

- CIP: 0011
- REQ-0005 validation note

## Progress Updates

### 2026-12-24
Task created with Proposed status, found while validating REQ-0005.
