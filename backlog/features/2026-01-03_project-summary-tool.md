---
id: "2026-01-03_project-summary-tool"
title: "Phase 4: Tenet Health and Requirement Coverage in whats-next"
status: "Ready"
priority: "High"
created: "2026-01-03"
last_updated: "2026-12-24"
category: "features"
owner: "Neil Lawrence"
dependencies: ["2026-01-03_yaml-frontmatter-standardization", "2026-01-03_simplify-requirements-framework", "2026-01-03_tenets-sustainability-process"]
related_cips: ["0011"]
---

# Task: Phase 4: Tenet Health and Requirement Coverage in whats-next

## Description

Implement Phase 4 of CIP-0011 as amended on 2026-12-24: extend `whats-next` with the project-summary analysis instead of building a separate `scripts/project_summary.py`. `whats-next` already parses every component's frontmatter and runs the structure validator (which checks cross-references), so this task adds the missing views of tenets and requirements and the next steps they imply.

## Acceptance Criteria

- [ ] Tenet health section: counts by status (Active, Under Review, Archived), tenets overdue for review from `last_reviewed` and `review_frequency`, declared `conflicts_with` pairs, and usage (requirements citing each tenet in `related_tenets`; unused tenets noted)
- [ ] Requirement coverage: counts by status, age of the oldest requirement that is not yet In Progress or later, and Ready requirements that no CIP lists in `related_requirements`
- [ ] Next steps for overdue tenet reviews, uncovered Ready requirements and declared conflicts
- [ ] `--tenets-only` flag, parallel to `--cip-only`, `--backlog-only` and `--requirements-only`
- [ ] Tests for the analysis, the flag and the next steps
- [ ] Timing test: a local-only run (`--no-git --no-github --skip-validation --no-update`) on a small fixture project finishes in under two seconds (REQ-0005)
- [ ] Canonical `templates/scripts/whats_next.py` and the runtime copy stay identical

## Implementation Notes

Superseded scope (2026-12-24): `scripts/project_summary.py`, the `./project-summary` wrapper and installer changes for it are not built. A second status tool would duplicate the `whats-next` scanners and split the status view (see CIP-0011 Amendments).

Tenet frontmatter parsing should share whatever Phase 3 adds for the lifecycle and overdue-review rules, so the validator and `whats-next` agree on what "overdue" means.

## Related

- CIP: 0011
- Requirements: REQ-0004, REQ-0005
- Depends on: Phase 3 (tenet lifecycle fields and review rules)

## Progress Updates

### 2026-01-03
Task created. Requires Phases 0, 1, 3 completion.

### 2026-12-24
Rescoped with CIP-0011's amendment: extend `whats-next` instead of creating `project_summary.py`. Moved to Ready.
