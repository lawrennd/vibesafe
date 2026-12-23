---
author: "Neil Lawrence"
created: "2026-12-23"
id: "001F"
last_updated: "2026-12-23"
status: "Proposed"
compressed: false
related_requirements:
  - "0016"  # No Secrets or Personal Information in VibeSafe Artifacts
  - "0006"  # Automated Process Conformance Validation
related_cips:
  - "0015"  # Human authorship enforcement (validator pattern)
  - "0016"  # CoE process (incident records)
tags:
  - privacy
  - security
  - validator
  - prompts
title: "Sensitive-Content Guard for Planning Artifacts"
---

# CIP-001F: Sensitive-Content Guard for Planning Artifacts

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

Add a prompt rule that planning artifacts never contain secrets or personal information, and that incidents and scenarios use descriptions and generic personas instead. Add an advisory scan to the structure validator that flags likely secrets and contact details in `cip/`, `backlog/`, `requirements/` and `coe/`, with an allowlist for intentional cases.

**Which requirements does this CIP address?** REQ-0016 (primary), REQ-0006 (validator check).

## Motivation

CoE `2026-12-23_recurring-agent-corrections` records corrections where:

- A CIP written about a credential leak reproduced the leaked keys.
- A CIP or backlog task named real people in a scenario that should have used a generic persona.
- Backlogs touching applications, assessments, or personal finances risked carrying identifying details into a committed (sometimes public) repository.

Planning files are committed directly to the default branch (CIP-001B) precisely so they are durable and shared; that makes leaks in them hard to undo.

## Detailed Description

### Prompt rule

New short section "Sensitive content" in [`templates/prompts/always-apply/vibesafe_general.md`](../templates/prompts/always-apply/vibesafe_general.md), referenced from the CIP, backlog, requirements and CoE prompts:

- Never write secrets (keys, tokens, passwords, credentialed URLs) into planning files. Refer to them by role ("the API token used by the sync job").
- Never write personal information about identifiable people (contact details, financial, health, assessment or application details). Use a generic persona ("an applicant", "Reviewer A").
- Incident records (CoEs, bug tasks) describe the leak, not its content.
- `author`, `owner` and deliberate contributor credit are required metadata, not personal information.

### Validator scan

New check in `scripts/validate_vibesafe_structure.py`, run by default as **warnings** (not errors):

| Category | Detection (initial) |
|---|---|
| Secrets | Common key formats (cloud provider access keys, `ghp_`/`github_pat_` tokens, `sk-` style API keys, private key headers), `password=`/`token=` assignments with literal values, URLs containing `user:pass@` |
| Contact details | Email addresses, phone-number patterns |

Scope: Markdown files under `cip/`, `backlog/`, `requirements/`, `coe/`; YAML frontmatter `author`/`owner` fields are excluded.

Allowlist: `.vibesafe/sensitive.yml`

```yaml
allow_emails:
  - "maintainers@example.org"
allow_patterns: []
ignore_paths: []
```

Each finding reports file, line, and category, with the matched text masked (first and last few characters only) so the validator's own output does not leak it.

A `--strict-sensitive` flag turns findings into errors for projects that want to block in CI.

### Tenet tensions

- **Simplicity** — Regex-based, no new dependencies; not a replacement for dedicated secret scanners on source code.
- **User autonomy** — Warnings by default; allowlist; strict mode opt-in.
- **Human authorship** — Names in `author`/`owner` are exempt by design.

### Alternatives considered

1. **Integrate an external secret scanner** — Better coverage of secrets, new dependency, no personal-information rules; rejected for the default, projects can add one.
2. **Name detection** — Too many false positives (authors, cited researchers); rejected. Prompt guidance covers personas.

## Implementation Plan

1. **Validation first**: fixture files with each secret and contact category, allowlisted cases, and frontmatter exclusions; tests for masking.
2. **Validator check** with `.vibesafe/sensitive.yml` and `--strict-sensitive`.
3. **Prompt section** "Sensitive content" and cross-references; regenerate platform files.
4. **Dogfood**: run on VibeSafe and allowlist any intentional addresses.

## Backward Compatibility

Additive; warnings only by default. Existing projects may see new warnings on first run, which is the intended detection.

## Testing Strategy

- Unit tests per pattern (true positives and near-miss negatives).
- Masking tests.
- Allowlist and ignore-path tests.
- Strict-mode exit code test.

## Related Requirements

- [REQ-0016](../requirements/req0016_no-sensitive-content-in-artifacts.md)
- [REQ-0006](../requirements/req0006_process-conformance-validation.md)

## Implementation Status

- [ ] Tests and fixtures for the scan
- [ ] Validator check, allowlist, strict mode
- [ ] Prompt section "Sensitive content"
- [ ] Dogfood on VibeSafe

## References

- CoE `2026-12-23_recurring-agent-corrections`
- CIP-0015 (validator enforcement pattern)
