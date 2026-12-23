---
category: bugs
created: '2026-12-23'
dependencies: ''
id: 2026-12-23_whats-next-test-reads-real-coe-dir
last_updated: '2026-12-23'
owner: 'Neil Lawrence'
priority: High
related_cips: []
no_cip_reason: 'Test-isolation bug; small fix in the test suite, no design change.'
status: Proposed
tags:
- backlog
- bugs
- whats-next
- tests
title: 'test_generate_next_steps_with_empty_requirements depends on the real coe/ directory'
---

# Task: test_generate_next_steps_with_empty_requirements depends on the real coe/ directory

## Description

`tests/test_whats_next.py::test_generate_next_steps_with_empty_requirements` calls `generate_next_steps` with empty CIP, backlog and requirements fixtures and expects the generic "review requirements" fallback step. But `generate_next_steps` calls `scan_coes()` (`scripts/whats_next.py`, around line 1405), which reads the repository's real `coe/` directory. Once that directory contains an Open or Analysed CoE, a "Close CoE" step appears, the fallback is suppressed, and the test fails.

Exposed on 2026-12-23 when CoE `2026-12-23_recurring-agent-corrections` (status Analysed) was added. The test passes with that file absent. The fault is in the test's isolation, not in `whats-next` behaviour.

## Acceptance Criteria

- [ ] The test patches `scan_coes` (or runs in a temporary directory) so its result does not depend on repository contents
- [ ] Other `generate_next_steps` tests are checked for the same dependency on real `coe/`, `cip/`, `backlog/` or `requirements/` contents
- [ ] The assertion is not weakened (REQ-0015)
- [ ] Full test suite passes with the Analysed CoE present

## Implementation Notes

Likely fix: `with mock.patch('whats_next.scan_coes', return_value={...empty...}):` around the call, matching the empty-fixture intent of the test.

## Related

- CoE: `coe/2026-12-23_recurring-agent-corrections.md` (exposed the bug)
- Requirement: REQ-0015 (test integrity)

## Progress Updates

### 2026-12-23
Task created with Proposed status, before any fix, following the backlog-first practice in REQ-0014.
