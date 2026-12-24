---
id: "2026-01-03_tenets-sustainability-process"
title: "Phase 3: Tenets Sustainability Process"
status: "Completed"
priority: "Medium"
created: "2026-01-03"
last_updated: "2026-12-24"
category: "features"
owner: "Neil Lawrence"
dependencies: ["2026-01-03_yaml-frontmatter-standardization"]
related_cips: ["0004", "0011"]
---

# Task: Phase 3: Tenets Sustainability Process

## Description

Implement Phase 3 of CIP-0011 as amended on 2026-12-24: add lifecycle management to tenets so they stay relevant (REQ-0004). The frontmatter fields already exist; this task makes the tooling use them and documents the review process.

## Acceptance Criteria

- [x] Tenet template has YAML frontmatter (`status`, `last_reviewed`, `review_frequency`, `conflicts_with`)
- [x] Existing VibeSafe tenets carry review metadata (status Active, `last_reviewed`, `review_frequency`)
- [x] `combine_tenets.py` takes the tenet title from frontmatter, so frontmatter-only tenets no longer render as "Project Tenet: Unknown" (test first)
- [x] Lifecycle Active → Under Review → Archived: Archived tenets are left out of generated agent rules and the combined tenet files; Under Review tenets are still generated
- [x] Validator warns when a tenet is overdue for review (`last_reviewed` plus `review_frequency`), and on unknown tenet statuses
- [x] Validator warns when a `conflicts_with` pair is one-sided or names a tenet that does not exist
- [x] Review checklist and review process documented in `templates/tenets/README.md`: when to review (on schedule, on deviation, on conflict), what to check, how to record the outcome
- [x] `tenets/vibesafe/README.md` describes how tenets actually reach agents (`combine_tenets.py` turns a project's own tenets into `project_tenet_*.mdc`; VibeSafe's tenets are not installed into user projects) and lists all current tenets, including `effortless-context-restoration`

## Implementation Notes

Superseded scope (2026-12-24): `scripts/generate_vibesafe_principles.py` and `vibesafe-principles.mdc` are dropped. VibeSafe's tenets already reach agents as per-tenet rules, and the hierarchy and conventions are already in the generated component prompts; a combined principles rule would duplicate both (see CIP-0011 Amendments). Conflict detection moves from `combine_tenets.py`, which runs only at install time, to the validator and `whats-next` (Phase 4).

Reviewing the tenets themselves is the tenet owner's judgement, not part of this task.

**Review Process** (lightweight, 10-15 minutes):
1. Scan active tenets
2. Check for recently documented deviations
3. Check declared conflicts
4. Update `last_reviewed`, or move the tenet to Under Review or Archived

**Learning from Deviations**:
When we violate a tenet, document:
- What decision was made
- Why we deviated
- Justified (tenet needs updating) or a mistake (recommit)?

## Related

- CIP: 0004, 0011 (CIP-0004 provides the foundation, CIP-0011 adds sustainability features)
- Depends on: 2026-01-03_yaml-frontmatter-standardization

**Note**: REQ-0004 (Sustainable and Relevant Tenets) is linked via CIP-0011, following VibeSafe's bottom-up linking pattern (Backlog → CIP → Requirement).

## Progress Updates

### 2026-01-03
Task created. Can proceed in parallel with Phase 1/2.

### 2026-12-24
Rescoped with CIP-0011's amendment: frontmatter and review dates were already done; principles generator dropped; added the `combine_tenets` title fix, lifecycle handling, validator checks and README correction. Moved to Ready.

Implemented (CIP-0011 Phase 3):
- `combine_tenets.py` parses both tenet formats through `parse_tenet()`; frontmatter `id`, `title` and `status` win. All eight VibeSafe rules now carry their real titles.
- Archived tenets are left out of the combined files and their rules are removed; changed rules are rewritten, unchanged ones left alone; `README.md` is no longer combined as a tenet.
- Validator: `check_tenet_reviews` (overdue or unknown `review_frequency`) and `check_tenet_conflicts` (missing, archived or one-sided `conflicts_with`), with `tenet_conflict_pairs()` ready for `whats-next`.
- "Reviewing Tenets" section in `templates/tenets/README.md` (lifecycle, triggers, checklist, recording the outcome); `tenets/vibesafe/README.md` corrected.
- Regenerated `tenets/vibesafe-tenets.md` and `.yaml`, which were stale since May 2025.
- Tests: `tests/test_combine_tenets.py`, `tests/test_validate_tenets.py`; 321 passing, changed lines fully covered.

The validator reports three one-sided conflicts in VibeSafe's own tenets (effortless-context-restoration lists user-autonomy and simplicity-of-use; human-authorship lists simplicity-of-use; none list it back). Resolving them is tenet content for the owner.
