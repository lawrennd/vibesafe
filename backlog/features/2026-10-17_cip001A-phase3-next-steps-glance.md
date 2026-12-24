---
id: "2026-10-17_cip001A-phase3-next-steps-glance"
title: "CIP-001A Phase 3: Soft next-steps and optional GitHub repo glance"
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
  - whats-next
---

# Task: CIP-001A Phase 3 — Soft next-steps and Layer 2 glance

## Description

Add soft Suggested Next Steps from link/state mismatches (hints only — never auto-change VibeSafe or GitHub status). Add optional Layer 2 repo glance: compact open PRs; optionally open issues with a conventional label if present. Keep glance small; do not dump the full tracker.

## Acceptance Criteria

- [x] Soft hints for useful mismatches (e.g. In Progress CIP with open PR; Completed backlog with still-open linked issue)
- [x] Layer 2 glance is compact and skippable with `--no-github`
- [x] No bidirectional status sync
- [x] Tests cover hint generation with mocked GitHub state
- [x] Performance budget documented (enrichment may exceed local-only 2s target)

## Implementation Notes

Label convention for optional issue glance (e.g. `vibesafe`) should be documented as optional, not required.

## Related

- CIP: 001A

## Progress Updates

### 2026-10-17

Task created at Ready after CIP-001A acceptance.

### 2026-12-24

Completed on `cip001A-optional-github-integration`. `github_steps()` adds hints, never actions, for four mismatches: an Accepted or In Progress CIP with an open PR; merged PRs on a CIP that is not yet Implemented (held back while another linked PR is open); a Completed or Abandoned task whose issue is still open; and an open task whose issue is closed. `github_glance()` lists up to five open PRs, naming the CIP whose declared branch each comes from, and up to five open issues labelled `vibesafe`. It is skipped when linked lookups have used half the 25-call budget and shown only in the full view. Performance and label notes are in `docs/source/whats_next_script.md`. Tests mock all GitHub state; 341 Python tests pass.
