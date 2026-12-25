---
id: "2026-12-24_constraint-mapping-pattern"
title: "Add a constraint mapping thinking tool to the patterns catalog"
status: "Proposed"
priority: "Low"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "documentation"
related_cips: ["0011"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- documentation
- requirements
- patterns
---

# Task: Constraint mapping pattern

## Description

REQ-0003 says the guidance should cover "identifying stakeholders, decomposing goals, mapping constraints". `docs/source/patterns/` has the first two; constraint mapping has no guide.

## Acceptance Criteria

- [ ] `docs/source/patterns/constraint-mapping.md` follows the structure of the existing patterns (when to use, example questions, worked example on a VibeSafe requirement)
- [ ] The pattern catalog README and `docs/source/index` list it
- [ ] The requirements agent prompt and `templates/requirements/README.md` mention it
- [ ] The Sphinx build passes with warnings treated as errors

## Related

- CIP: 0011
- REQ-0003

## Progress Updates

### 2026-12-24
Task created with Proposed status, found while reviewing REQ-0003.
