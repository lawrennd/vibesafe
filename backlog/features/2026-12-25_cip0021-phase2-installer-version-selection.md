---
id: "2026-12-25_cip0021-phase2-installer-version-selection"
title: "CIP-0021 Phase 2: installer version selection and bootstrap"
status: "Ready"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "features"
related_cips: ["0021"]
owner: "Neil Lawrence"
dependencies: ["2026-12-25_cip0021-phase0-version-tests"]
tags:
- backlog
- features
- installer
- versioning
---

# Task: CIP-0021 Phase 2, installer version selection and bootstrap

## Description

Add `VIBESAFE_VERSION` to `scripts/install-minimal.sh`. It accepts a tag, branch, SHA or `latest`. When unset, it resolves the latest tag with `git ls-remote --tags --sort=-v:refname` and falls back to `main` if there are no tags. The script fetched from `main` clones the requested version, then runs that clone's installer with `VIBESAFE_TEMPLATES_DIR` pointing at the clone and `VIBESAFE_BOOTSTRAPPED=1` set to stop a second hand-over.

## Acceptance Criteria

- [ ] `VIBESAFE_VERSION` selects a tag, branch, SHA or `latest`
- [ ] An unset `VIBESAFE_VERSION` installs the latest tag, or `main` when no tag exists
- [ ] An unknown ref fails with a clear message and leaves the project unchanged
- [ ] The bootstrap hands over to the cloned version's installer exactly once
- [ ] A test installs v0.2.0 through the bootstrap
- [ ] The Phase 0 installer tests pass

## Related

- CIP: 0021
- REQ-0017, REQ-0007

## Progress Updates

### 2026-12-25
Task created with Ready status after CIP-0021 was accepted.
