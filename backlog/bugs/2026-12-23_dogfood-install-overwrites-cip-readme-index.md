---
id: "2026-12-23_dogfood-install-overwrites-cip-readme-index"
title: "Dogfood install overwrites VibeSafe's own CIP index in cip/README.md"
status: "Proposed"
priority: "Low"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "bugs"
related_cips: []
owner: "Neil Lawrence"
dependencies: []
tags:
  - backlog
  - installer
  - dogfooding
---

# Task: Dogfood install overwrites VibeSafe's own CIP index

> Standalone task (no CIP work branch), so it lives on the default branch.

## Description

In the VibeSafe repository, `cip/README.md` is both a system file deployed from `templates/cip/README.md` and the hand-maintained list of VibeSafe's own CIPs (it is tracked). Running the installer from local templates (`VIBESAFE_SKIP_CLONE=true VIBESAFE_TEMPLATES_DIR=$PWD bash scripts/install-minimal.sh`) replaces it with the template and drops the list. Found while dogfooding CIP-001C Phase 2; the file was restored with `git restore`.

Downstream projects are not affected in the same way unless they also keep their CIP list in `cip/README.md`; worth checking.

## Acceptance Criteria

- [ ] Decide where VibeSafe's own CIP list lives (for example a separate index file, or generated from CIP frontmatter as `backlog/index.md` is)
- [ ] Dogfood install no longer changes tracked user content
- [ ] Check whether downstream projects keep CIP lists in `cip/README.md` and would lose them on reinstall

## Related

- CIP: 000E (clean installation), CIP-001C Phase 4 dogfood log

## Progress Updates

### 2026-12-23
Task created at Proposed on the default branch.
