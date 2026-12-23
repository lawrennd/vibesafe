---
id: "0015"
title: "Test Integrity and Coverage Preservation"
status: "Proposed"
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-23"
related_tenets:
  - validation-led-development
  - human-authorship
stakeholders:
  - developers
  - project-maintainers
  - ai-assistants
tags:
  - testing
  - coverage
  - agents
---

# REQ-0015: Test Integrity and Coverage Preservation

> **Remember**: Requirements describe **WHAT** should be true (outcomes), not HOW to achieve it.

## Description

Tests are the executable specification. A failing test is evidence about the code, so it is not made to pass by weakening it: tolerances are not loosened, assertions are not removed or skipped, and expected values are not rewritten to match whatever the code now produces, unless a human has agreed that the specification itself was wrong.

Changes are tested before they are offered for review or merged, using the project's own suite locally rather than relying only on remote CI. Test coverage of changed code meets the project's expectations at the time of merge, and overall coverage does not silently drop.

**Why this matters**: Validation-led development only works if validators keep their meaning. An agent under pressure to "make the tests pass" can destroy that meaning in one line. Human authorship requires that changes to the specification are human decisions.

**Who benefits**: Maintainers trusting green CI; users relying on numerical or behavioural guarantees; reviewers judging PRs.

## Acceptance Criteria

- [ ] Assistants do not relax tolerances, delete/skip assertions or tests, or rewrite expected values to make failures pass without explicit human agreement
- [ ] When a test fails, the assistant reports the discrepancy and its likely cause rather than hiding it
- [ ] The local test suite is run before a PR is opened or a merge is performed
- [ ] Projects can declare a coverage expectation (overall and for changed code) that status and validation tooling can read
- [ ] When a project declares a coverage expectation, changes below it are flagged before merge
- [ ] Projects that declare no coverage expectation are unaffected

## Notes (Optional)

**Out of scope**: Choosing a specific coverage tool or CI provider.

## References

- **Related Tenets**: validation-led-development, human-authorship
- **Origin**: CoE `2026-12-23_recurring-agent-corrections`

## Progress Updates

### 2026-12-23
Requirement created at Proposed status from CoE `2026-12-23_recurring-agent-corrections`.
