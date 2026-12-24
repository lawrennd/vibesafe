---
id: "2026-10-17_cip001A-phase4-dogfood"
title: "CIP-001A Phase 4: Dogfood GitHub links on VibeSafe artifacts"
status: "Completed"
priority: "Medium"
created: "2026-10-17"
last_updated: "2026-12-24"
category: "features"
related_cips: ["001A"]
owner: "Neil Lawrence"
dependencies:
  - "2026-10-17_cip001A-phase2-whats-next-layer1"
tags:
  - backlog
  - github
  - dogfood
---

# Task: CIP-001A Phase 4 — Dogfood on VibeSafe

## Description

Link a small set of real VibeSafe CIP/backlog (and optionally CoE) artifacts to existing GitHub Issues/PRs/Discussions where useful. Run `./whats-next` with and without auth and with `--no-github` to confirm graceful behaviour. Update CIP-001A / REQ-0011 status when Phases 0–3 are verified.

## Acceptance Criteria

- [x] At least a few active artifacts carry real `github_*` frontmatter links
- [x] Manual check: enrichment works when `gh` auth is healthy
- [x] Manual check: silent skip when auth fails or `--no-github`
- [x] CIP-001A implementation checklist updated; consider Implemented → Closed after review
- [x] REQ-0011 acceptance criteria checked off where satisfied

## Implementation Notes

Do not invent Issues just for dogfood. Prefer existing PRs/issues. Auth may need `gh auth login` on the maintainer machine — that is environmental, not a code defect.

## Related

- CIP: 001A

## Progress Updates

### 2026-10-17

Task created at Ready after CIP-001A acceptance.

### 2026-12-24

Completed. The repository has no GitHub issues and no `vibesafe` label, so the real links are PRs: CIP-001A `[11]`, CIP-001B `[14]`, CIP-001C `[16, 17]`, CIP-0016 `[13]`, and the installer bug `[15]`. Manual runs on the maintainer machine:

- `gh` authenticated: linked PR states shown beside CIP-001A and CIP-001B, GitHub section with "Open PRs: 0", and the hint that PR #11 is merged while CIP-001A was still In Progress. About 4 seconds.
- Auth broken with an empty temporary `GH_CONFIG_DIR`: no GitHub output and no error, 0.3 seconds.
- `--no-github`: no GitHub output, 0.2 seconds.

Dogfooding changed one rule: the merged-PR hint now covers only Accepted and In Progress CIPs, because the PR that proposes a CIP normally merges while the CIP is still Proposed (CIP-001B and PR #14). REQ-0011 criteria ticked and the requirement marked Implemented; CIP-001A marked Implemented, awaiting review before Closed.
