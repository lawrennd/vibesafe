---
category: bugs
created: "2026-12-23"
id: 2026-12-23_installer-deletes-small-project-venv-and-generates-template-rule
last_updated: "2026-12-23"
priority: High
related_cips: []
owner: Neil Lawrence
status: Completed
github_prs: [15]
title: Installer deletes small project .venv and turns tenet_template.md into an always-applied rule
tags:
  - bug
  - installation
  - venv
  - tenets
---

# Bug: Installer deletes small project `.venv` and generates a rule from `tenet_template.md`

## Description

Installing VibeSafe into `SheffieldML/gp-scuderia` exposed two defects in `scripts/install-minimal.sh`.

### 1. A small project `.venv` is deleted

The legacy-venv migration treated `.venv` as VibeSafe's own if it contained PyYAML and `pip list` printed fewer than 15 lines. gp-scuderia's `.venv` held `pyyaml`, `jsonschema` and `numpy` with their dependencies, so it passed the heuristic and was removed. Any lean project venv that happens to use PyYAML is at risk; the user loses their environment without warning.

### 2. `tenet_template.md` becomes an always-applied Cursor rule

`combine_tenets.py` generated a `project_tenet_<stem>.mdc` rule for every `tenets/*.md` file except `README.md`. The installer copies `tenet_template.md` into `tenets/`, so every install produced `.cursor/rules/project_tenet_tenet_template.mdc` with `alwaysApply: true`, injecting placeholder text into every agent session. The same file was present in `lawrennd/ods`.

## Acceptance Criteria

- [x] A `.venv` is migrated only if it holds nothing beyond PyYAML, python-frontmatter and the packaging tools (`pip`, `setuptools`, `wheel`)
- [x] A project `.venv` containing PyYAML plus any other package survives installation
- [x] `combine_tenets.py` skips `README.md`, `tenet_template.md` and `vibesafe-tenets.md`
- [x] Reinstalling removes a stale `project_tenet_tenet_template.mdc` (and `project_tenet_vibesafe-tenets.mdc`)
- [x] Regression tests in `scripts/test/install-test.bats` for both cases, failing before the fix

## Implementation Notes

- `is_legacy_vibesafe_venv` in `install-minimal.sh` replaces the line-count heuristic with an allow-list of package names.
- `NOT_TENETS` in `templates/tenets/combine_tenets.py` lists the non-tenet files in `tenets/`.
- `cleanup_spurious_cursor_rules` gains the two rule names so existing installs are repaired on update.

## Related

- Bug: `2026-01-25_fix-installation-tests-venv-migration-and-combine-tenets-path`

## Progress Updates

### 2026-12-23
Found while installing into gp-scuderia (its `.venv` was rebuilt by hand). Fixed with regression tests; status Completed.
