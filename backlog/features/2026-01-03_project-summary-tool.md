---
id: "2026-01-03_project-summary-tool"
title: "Phase 4: Tenet Health and Requirement Coverage in whats-next"
status: "Completed"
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

- [x] Tenet health section: counts by status (Active, Under Review, Archived), tenets overdue for review from `last_reviewed` and `review_frequency`, declared `conflicts_with` pairs, and usage (requirements citing each tenet in `related_tenets`; unused tenets noted)
- [x] Requirement coverage: counts by status, age of the oldest unaddressed requirement (Proposed or Ready, and listed by no CIP), and Ready requirements that no CIP lists in `related_requirements`
- [x] Next steps for overdue tenet reviews, uncovered Ready requirements and declared conflicts
- [x] `--tenets-only` flag, parallel to `--cip-only`, `--backlog-only` and `--requirements-only`
- [x] Tests for the analysis, the flag and the next steps
- [x] Timing test: a local-only run (`--no-git --no-github --skip-validation --no-update`) on a small fixture project finishes in under two seconds (REQ-0005)
- [x] Canonical `templates/scripts/whats_next.py` and the runtime copy stay identical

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

Implemented (CIP-0011 Phase 4), after merging the CIP-001A branch for the shared validator loader:
- `tenet_health()` and `requirement_coverage()` in `whats_next.py`, built on the validator's `tenet_records`, `tenet_review_due` and `tenet_conflict_pairs`, so both tools agree on what "overdue" means.
- "Tenets" and "Requirements" sections replace the legacy requirements-framework display (patterns, prompts, integrations from `ai-requirements/`).
- Next steps: overdue reviews (naming declared conflicts to check), unfinished Under Review tenets, Ready requirements with no CIP, and unaddressed requirements older than 90 days. Frontmatter health replaces the modification-time review hint.
- A requirement that a CIP lists counts as addressed: the first real run flagged REQ-0001 to REQ-0003 as stuck in Ready although CIP-0011 covers them.
- `--tenets-only`; `tenet_health` and `requirement_coverage` added to the local-hook context.
- `tests/test_whats_next_summary.py` (26 tests, including under-two-seconds local-only runs on a fixture and on this repository); 403 pytest and 56 bats tests pass. A local-only run on this repository takes about 0.15 s; a default run with `--no-github` took 0.5-0.7 s idle and 2.8-3.4 s at load average 13, the extra time going to the validator subprocess and pure-Python YAML parsing, so the timing tests leave validation out.
