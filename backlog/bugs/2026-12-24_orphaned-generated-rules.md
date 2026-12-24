---
id: "2026-12-24_orphaned-generated-rules"
title: "Generated agent rules with no source survive reinstall"
status: "Proposed"
priority: "High"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "bugs"
related_cips: ["0011"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- bugs
- installer
- tenets
---

# Task: Remove orphaned generated agent rules

## Description

`combine_tenets.py` removes the `project_tenet_*.mdc` rule of an Archived tenet, and `scripts/install-minimal.sh` deletes a fixed list of known bad names. Neither removes a generated rule whose source no longer exists, so stale rules load into every agent session.

VibeSafe's own `.cursor/rules/` currently holds:
- `project_tenet_effortless-context-restoration-gaps.mdc`, which has no source tenet and loads as "Project Tenet: Unknown"
- `requirements_rule.md` and `requirements_rule.mdc`, which duplicate `requirements.mdc` and are no longer generated
- `project_tenet_tenet_template.mdc` and `project_tenet_vibesafe-tenets.mdc`, which are on the installer's list but remain because this checkout has not been reinstalled since

Leave these files in place until the fix is tested against them.

The tracked `templates/.cursor/rules/` directory is a stale legacy copy too: it still holds `requirements_rule.md`, `requirements_rule.mdc` and VibeSafe's own `project_tenet_validation-led-development.mdc`. The installer only copies it when `templates/prompts/` is missing, so either remove it or regenerate it from `templates/prompts/`.

## Acceptance Criteria

- [ ] Generating prompts removes any `project_tenet_*.mdc` with no matching Active or Under Review tenet
- [ ] Reinstall removes retired framework rule names (including `requirements_rule.md` and `requirements_rule.mdc`) without touching user-written rules
- [ ] Rules that are not VibeSafe-generated are never deleted
- [ ] Tests cover the orphaned, retired and user-written cases
- [ ] VibeSafe's own `.cursor/rules/` is clean after reinstall

## Implementation Notes

Decide how to tell a generated rule from a user-written one with the same prefix, for example a generated-by marker in the rule header, before deleting anything.

## Related

- CIP: 0011
- REQ-0008 validation note

## Progress Updates

### 2026-12-24
Task created with Proposed status, found while validating REQ-0008.
