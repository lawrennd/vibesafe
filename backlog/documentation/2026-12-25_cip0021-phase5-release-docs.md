---
id: "2026-12-25_cip0021-phase5-release-docs"
title: "CIP-0021 Phase 5: document releases and pinned installs"
status: "Ready"
priority: "Medium"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "documentation"
related_cips: ["0021"]
owner: "Neil Lawrence"
dependencies: ["2026-12-25_cip0021-phase2-installer-version-selection", "2026-12-25_cip0021-phase4-whats-next-version"]
tags:
- backlog
- documentation
- versioning
---

# Task: CIP-0021 Phase 5, document releases and pinned installs

## Description

Document the release process and how users install a specific version, once the behaviour exists.

## Acceptance Criteria

- [ ] `workflow.md` describes the release process: human-authorised annotated tag on the merge commit, GitHub Release with notes, semver rules for 0.x
- [ ] README, `getting_started.md` and the `vibesafe_update` prompt explain `VIBESAFE_VERSION` and the versioned raw URL
- [ ] REQ-0007's "latest version" wording matches the latest-tag default
- [ ] The docs build passes under `-W`
- [ ] Manual check from CIP-0021's testing strategy done: install v0.2.0 into a scratch project, reinstall with `VIBESAFE_VERSION=main`, and confirm `installed.yml` and `whats-next` both change

## Related

- CIP: 0021
- REQ-0017, REQ-0007

## Progress Updates

### 2026-12-25
Task created with Ready status after CIP-0021 was accepted.
