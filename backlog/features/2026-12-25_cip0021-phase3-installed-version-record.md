---
id: "2026-12-25_cip0021-phase3-installed-version-record"
title: "CIP-0021 Phase 3: installed-version record"
status: "Ready"
priority: "Medium"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "features"
related_cips: ["0021"]
owner: "Neil Lawrence"
dependencies: ["2026-12-25_cip0021-phase2-installer-version-selection"]
tags:
- backlog
- features
- installer
- versioning
---

# Task: CIP-0021 Phase 3, installed-version record

## Description

The installer writes `.vibesafe/installed.yml` with `version`, `ref` and `commit`, and no install date, so reinstalling the same version produces no diff. The file is committed as a record of what the project last installed; it is not a pin and the installer never reads it to choose a version. The installer also writes a gitignored stamp, `scripts/.vibesafe-version`, next to the installed scripts so later phases can detect a mismatch.

## Acceptance Criteria

- [ ] `.vibesafe/installed.yml` is written on every install and is unchanged by reinstalling the same version
- [ ] `scripts/.vibesafe-version` is written and gitignored
- [ ] The installer does not read `installed.yml` when choosing a version
- [ ] The exception to REQ-000A (one committed system-owned file) is documented in CIP-0021 and the file's header comment
- [ ] The Phase 0 `installed.yml` test passes

## Related

- CIP: 0021
- REQ-0017

## Progress Updates

### 2026-12-25
Task created with Ready status after CIP-0021 was accepted.
