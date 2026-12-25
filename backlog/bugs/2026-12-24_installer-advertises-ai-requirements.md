---
id: "2026-12-24_installer-advertises-ai-requirements"
title: "Installer still advertises and creates the deprecated ai-requirements/ directory"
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
- installer
- requirements
---

# Task: Stop the installer pointing users at ai-requirements/

## Description

CIP-0011 replaced `ai-requirements/` with a flat `requirements/` directory, but `scripts/install-minimal.sh` still refers to the old framework in two places:

- `preserve_project_readme()` writes a new project's `README.md` listing `ai-requirements/` and telling users to "Use the AI-Requirements framework". That directory is not installed, and the README omits `requirements/` and `coe/`. Confirmed on a fresh install on 2026-12-24.
- `install_minimal_system_files()`, the fallback used when no template source is available, creates `ai-requirements/README.md`.

## Acceptance Criteria

- [ ] The generated project README lists the installed components (`tenets/`, `requirements/`, `cip/`, `backlog/`, `coe/`) and no `ai-requirements/`
- [ ] The offline fallback creates `requirements/` with a README and template, not `ai-requirements/`
- [ ] Existing project READMEs are still never overwritten
- [ ] Bats tests cover both paths
- [ ] REQ-0002's "no unused subdirectories" criterion is ticked

## Related

- CIP: 0011
- REQ-0002

## Progress Updates

### 2026-12-24
Task created with Proposed status, found while reviewing REQ-0002.
