---
id: "2026-12-25_cip0021-phase4-whats-next-version"
title: "CIP-0021 Phase 4: show the installed version in whats-next and the validator"
status: "Ready"
priority: "Medium"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "features"
related_cips: ["0021"]
owner: "Neil Lawrence"
dependencies: ["2026-12-25_cip0021-phase3-installed-version-record"]
tags:
- backlog
- features
- whats-next
- versioning
---

# Task: CIP-0021 Phase 4, show the installed version

## Description

`whats-next` prints the installed VibeSafe version in its header, or "unknown" when `.vibesafe/installed.yml` is absent. The validator warns when `installed.yml` and `scripts/.vibesafe-version` disagree, which means the committed record and the local install have drifted. An opt-in `--check-update` flag compares against the latest remote tag; it is off by default so `whats-next` stays offline.

## Acceptance Criteria

- [ ] `whats-next` header shows the version, or "unknown" without `installed.yml`
- [ ] The validator warns (does not fail) on a record/stamp mismatch
- [ ] `--check-update` reports a newer tag when one exists and makes no network call without the flag
- [ ] Python tests cover the header with and without `installed.yml`

## Related

- CIP: 0021
- REQ-0017

## Progress Updates

### 2026-12-25
Task created with Ready status after CIP-0021 was accepted.
