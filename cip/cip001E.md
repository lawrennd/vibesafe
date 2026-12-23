---
author: "Neil Lawrence"
created: "2026-12-23"
id: "001E"
last_updated: "2026-12-23"
status: "Proposed"
compressed: false
related_requirements:
  - "0015"  # Test Integrity and Coverage Preservation
related_cips:
  - "0011"  # Validation-led structure validator
  - "001B"  # CIP-Owned Work Branches (PR route)
  - "001C"  # Agent conduct (merge needs explicit request)
tags:
  - testing
  - coverage
  - agents
  - prompts
title: "Test Integrity and Coverage Gates"
---

# CIP-001E: Test Integrity and Coverage Gates

> **Note**: CIPs describe HOW to achieve requirements (WHAT).
> Use `related_requirements` to link to the requirements this CIP implements.

> **Compression Metadata**: The `compressed` field tracks whether this CIP's key decisions have been compressed into formal documentation. Set to `false` by default. After closing a CIP and updating formal documentation with its essential outcomes, set `compressed: true`.

## Status

- [x] Proposed - Initial idea documented (2026-12-23)
- [ ] Accepted - Approved, ready to start work
- [ ] In Progress - Actively being implemented
- [ ] Implemented - Work complete, awaiting verification
- [ ] Closed - Verified and complete
- [ ] Rejected - Will not be implemented
- [ ] Deferred - Postponed

## Summary

Tell agents plainly that a failing test is evidence, not an obstacle: no loosening tolerances, skipping, deleting, or rewriting expected values without human agreement. Require a local test run before a PR or merge. Let projects declare coverage expectations in `.vibesafe/testing.yml` that `whats-next` can surface and agents must check before offering a PR.

**Which requirements does this CIP address?** REQ-0015.

## Motivation

CoE `2026-12-23_recurring-agent-corrections` records:

- A numerical tolerance loosened until a test passed, where the discrepancy (around 1e-2) indicated a real error.
- A PR merged with poor patch coverage.
- Merges performed before the locally suggested tests had been run.
- Repeated requests to reach a coverage level (for example 80%) before submitting a PR.

The current general prompt says "test before committing" and "coverage maintained or improved", but does not forbid weakening tests and gives agents no project-specific threshold to check.

## Detailed Description

### Prompt rules

New section "Test integrity" in [`templates/prompts/always-apply/vibesafe_general.md`](../templates/prompts/always-apply/vibesafe_general.md):

1. **Never make a failing test pass by weakening it.** Do not loosen tolerances, add skips/xfails, delete assertions or tests, or regenerate expected values from current output — unless the human agrees the specification was wrong. Then record why (commit message and backlog/CIP).
2. **Report failures honestly.** State the discrepancy, its size, and the likely cause. A "fix" that changes only the test needs to be called out as such.
3. **Run the local suite before a PR or a merge** — the project's documented command, or `.vibesafe/testing.yml: test_command`.
4. **Check coverage before offering a PR** when the project declares expectations; report the numbers in the PR description.
5. **Merging remains an explicit human request** (CIP-001C); low coverage or failing tests are reported, not merged over.

### Project configuration

Optional `.vibesafe/testing.yml`, following the `.vibesafe/documentation.yml` convention:

```yaml
test_command: "pytest -q"
coverage_command: "pytest --cov=src --cov-report=json"
coverage_report: "coverage.json"   # JSON report path (coverage.py format)
min_total_coverage: 80              # optional, percent
min_patch_coverage: 80              # optional, percent for changed lines
```

All keys optional. With no file, behaviour is unchanged.

### whats-next

When `.vibesafe/testing.yml` exists and `coverage_report` is present and readable, `whats-next` shows total coverage against `min_total_coverage` and recommends attention when below. It does not run tests itself (no side effects, no slow status).

Patch coverage is reported only when the agent or CI computes it (for example with `diff-cover`); VibeSafe does not add that dependency, but the prompt names the threshold so agents know what to check.

### Tenet tensions

- **Simplicity** — Configuration is optional; no new dependencies; `whats-next` reads an existing report rather than running tools.
- **User autonomy** — Thresholds are the project's choice; none are imposed.
- **Validation-led development** — This CIP protects the meaning of validators, which the tenet depends on.

### Alternatives considered

1. **VibeSafe runs coverage itself** — Tool- and language-specific, slow; rejected.
2. **Detect weakened tolerances automatically** — Possible heuristics (diffs that only touch `rtol`/`atol`/`skip`), but noisy; deferred to a possible later advisory.

## Implementation Plan

1. **Validation first**: tests for `testing.yml` parsing and coverage-report reading (present, absent, malformed).
2. **Prompt section** "Test integrity"; regenerate platform files.
3. **whats-next** coverage display and recommendation.
4. **Dogfood**: add `.vibesafe/testing.yml` to VibeSafe using its existing coverage script.

## Backward Compatibility

Additive. Projects without `.vibesafe/testing.yml` see only new prompt guidance.

## Testing Strategy

- Config and report parsing unit tests with fixtures.
- `whats-next` output tests above and below threshold.

## Related Requirements

- [REQ-0015](../requirements/req0015_test-integrity.md)

## Implementation Status

- [ ] Tests for config and report parsing
- [ ] Prompt section "Test integrity"
- [ ] whats-next coverage display
- [ ] Dogfood `.vibesafe/testing.yml`

## References

- CoE `2026-12-23_recurring-agent-corrections`
- Tenet: validation-led-development
