---
id: "2026-12-24_validator-in-ci"
title: "Run the structure validator on VibeSafe in CI"
status: "Proposed"
priority: "Medium"
created: "2026-12-24"
last_updated: "2026-12-24"
category: "infrastructure"
related_cips: ["0011"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- infrastructure
- validation
- ci
---

# Task: Run the structure validator in CI

## Description

`templates/scripts/validate_vibesafe_structure.py` runs locally through a manually installed pre-commit hook, but no GitHub Actions workflow runs it against the repository. A contributor without the hook, or a PR edited on GitHub, can merge structure errors unnoticed.

## Acceptance Criteria

- [ ] A workflow step runs `python templates/scripts/validate_vibesafe_structure.py` on pull requests and pushes to `main`
- [ ] Errors fail the check; warnings are shown but do not fail it
- [ ] The step runs from a clean checkout without the installer
- [ ] REQ-0006's pre-commit or CI criterion can be ticked

## Related

- CIP: 0011
- REQ-0006

## Progress Updates

### 2026-12-24
Task created with Proposed status, found while reviewing REQ-0006.
