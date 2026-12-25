---
id: "2026-12-25_cip0021-phase0-version-tests"
title: "CIP-0021 Phase 0: tests for versioned installs"
status: "Ready"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
category: "infrastructure"
related_cips: ["0021"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- infrastructure
- testing
- versioning
---

# Task: CIP-0021 Phase 0, tests for versioned installs

## Description

Write the tests that specify CIP-0021 before implementing it. The installer tests run against a local fixture git repository with two tags and an untagged `main` commit, so they need no network.

## Acceptance Criteria

- [ ] A fixture git repository with two tags and an untagged `main` commit is built inside the bats tests
- [ ] Bats tests cover `VIBESAFE_VERSION` set to a tag, a branch, a SHA, `latest`, an unknown ref (clean failure), and unset (latest tag)
- [ ] A Python test checks that every stated version (`pyproject.toml`, Sphinx `conf.py`) agrees
- [ ] A test checks that `.vibesafe/installed.yml` is written with `version`, `ref` and `commit`, and survives reinstall
- [ ] New tests fail for the expected reason before Phases 1 to 3; existing tests still pass

## Related

- CIP: 0021
- REQ-0017

## Progress Updates

### 2026-12-25
Task created with Ready status after CIP-0021 was accepted.
