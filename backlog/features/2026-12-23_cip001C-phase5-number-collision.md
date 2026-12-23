---
id: "2026-12-23_cip001C-phase5-number-collision"
title: "CIP-001C Phase 5: CIP number collision tripwire and push prompt"
status: "Proposed"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
category: "features"
related_cips: ["001C"]
owner: "Neil Lawrence"
dependencies: []
tags:
  - backlog
  - validation
  - whats-next
  - numbering
---

# Task: CIP-001C Phase 5 — Number collision tripwire and push prompt

> Backlog tasks execute CIP HOW. Linked via `related_cips`.

## Description

A CIP number is locked only once its commit reaches the shared remote. Detect collisions with the already-fetched remote default branch, remind the human that unpushed CIP commits have not locked their numbers, and teach agents the numbering and collision procedure. Spawned by `coe/2026-12-23_cip-number-collision.md`.

## Acceptance Criteria

- [ ] Validator warns when a CIP id exists in the `origin/<default>` tree with a different title; silent when titles match or the ref is absent; never fetches
- [ ] `whats-next` notes when the local default branch has unpushed commits that add or accept CIPs ("numbers not locked until pushed")
- [ ] Canonical CIP prompt: choose the next number free on local and `origin/<default>` after a fetch; after Proposed and acceptance commits, ask the human whether to push; collision procedure (first on the remote keeps the number; renumber the other with a note; merge, do not rebase)
- [ ] Tests first, in a temporary repository with a fake `origin/main` ref

## Related

- CIP: 001C
- CoE: 2026-12-23_cip-number-collision

## Progress Updates

### 2026-12-23
Created at Proposed on the CIP-001C work branch, alongside the proposed Phase 5 amendment to CIP-001C. Awaiting the author's approval of the amendment.
