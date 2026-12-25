---
id: "2026-12-24_frontmatter-schema-drift"
title: "Bring the YAML frontmatter schema doc in line with practice"
status: "Proposed"
priority: "Medium"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "documentation"
related_cips: ["0011"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- documentation
- yaml
---

# Task: Bring the frontmatter schema doc in line with practice

## Description

`docs/source/yaml_frontmatter_schema.md` is the documented schema for REQ-0001, but it has drifted from what templates, the validator and VibeSafe's own files use.

## Acceptance Criteria

- [ ] Requirement statuses match `requirements/README.md` and the validator (remove "Refined" unless it is valid)
- [ ] CIP fields include `compressed`, `github_prs`, `github_issues` and `github_discussions`
- [ ] Backlog fields include `no_cip_reason` and the `github_*` fields
- [ ] A CoE section documents CoE frontmatter (`coe/coe_template.md`)
- [ ] Tenet `review_frequency` values match the validator (including Semi-annual)
- [ ] Each field listed is accepted by the validator, and each validator field is listed
- [ ] REQ-0001's schema documentation criterion is ticked

## Implementation Notes

Compare the doc against `templates/scripts/validate_vibesafe_structure.py` (required and optional fields per component) and the templates. A test that cross-checks the two would stop future drift.

## Related

- CIP: 0011
- REQ-0001

## Progress Updates

### 2026-12-24
Task created with Proposed status, found while reviewing REQ-0001.
