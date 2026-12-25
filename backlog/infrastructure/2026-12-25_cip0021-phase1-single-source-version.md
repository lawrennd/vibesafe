---
id: "2026-12-25_cip0021-phase1-single-source-version"
title: "CIP-0021 Phase 1: one authoritative version"
status: "Ready"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "infrastructure"
related_cips: ["0021"]
owner: "Neil Lawrence"
dependencies: ["2026-12-25_cip0021-phase0-version-tests"]
tags:
- backlog
- infrastructure
- versioning
---

# Task: CIP-0021 Phase 1, one authoritative version

## Description

Make `[tool.poetry] version` in `pyproject.toml` the only place the version is written. Sphinx `docs/source/conf.py` reads it, using `tomllib` where available and a regex otherwise, and the unused `[tool.sphinx]` table is removed.

## Acceptance Criteria

- [ ] `docs/source/conf.py` derives `version` and `release` from `pyproject.toml`
- [ ] `[tool.sphinx]` is removed from `pyproject.toml`
- [ ] The Phase 0 version-consistency test passes
- [ ] `docs/test_build.py` still builds cleanly under `-W`

## Related

- CIP: 0021
- REQ-0017

## Progress Updates

### 2026-12-25
Task created with Ready status after CIP-0021 was accepted.
