---
id: "2026-12-27_gitignore-misses-requirements-files"
title: "Installer does not ignore the requirements/ system files it overwrites"
status: "In Progress"
priority: "Medium"
created: "2026-12-27"
last_updated: "2026-12-27"
category: "bugs"
related_cips: ["000F", "0011"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- installer
- gitignore
---

# Task: Ignore the `requirements/` system files

> **Note**: Backlog tasks are DOING the work defined in CIPs (HOW).

## Description

`scripts/install-minimal.sh` copies `requirements/README.md` and
`requirements/requirement_template.md` into a project and overwrites them on
every install. `get_vibesafe_gitignore_entries()` covers the matching files in
`backlog/`, `cip/`, `coe/` and `tenets/`, but for requirements it lists only the
deprecated `ai-requirements/` paths.

Projects therefore see the two files as untracked, or commit them and get an
unexplained change each time the template is updated.

## Acceptance Criteria

- [x] A new install ignores both files.
- [x] Re-installing adds the entries to an existing VibeSafe section.
- [x] A project's own requirements (`requirements/reqXXXX_*.md`) are not ignored.
- [x] A test fails if a file added to `templates/requirements/` is not ignored.

## Implementation Notes

- An ignore rule does not affect files that are already tracked. Projects that
  committed them also need, once:
  `git rm --cached requirements/README.md requirements/requirement_template.md`

## Related

- CIP: 000F (gitignore protection), 0011 (requirements framework)

## Progress Updates

### 2026-12-27

Task created and fix implemented on `ignore-requirements-system-files`.
