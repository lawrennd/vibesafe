---
created: '2026-01-03'
id: '0006'
last_updated: '2026-12-24'
priority: High
related_tenets:
- validation-led-development
stakeholders:
- developers
- maintainers
- vibesafe-itself
status: Ready
tags:
- validation
- quality
- automation
- dogfooding
title: Automated Process Conformance Validation
---

# Requirement 0006: Automated Process Conformance Validation

## Description

VibeSafe should validate that it follows its own processes and principles. Automated scripts should check that components conform to established patterns: proper YAML frontmatter, valid cross-references, requirements focus on outcomes (WHAT), and status consistency across related components.

This validation should run as part of testing/CI to catch process violations early. It should provide helpful feedback when violations occur, not just fail silently. The validation should be fast enough to run frequently without disrupting workflow.

By validating our own conformance, we demonstrate VibeSafe's principles in action and build confidence that the system works as designed.

## Acceptance Criteria

- [ ] Script validates YAML frontmatter in all component types
- [x] Script validates cross-references (requirements ↔ CIPs ↔ backlog)
- [ ] Script warns if requirements appear to describe implementation (HOW not WHAT)
- [ ] Script checks status consistency across related components
- [x] Script validates required fields are present
- [x] Validation errors provide clear, actionable feedback
- [x] Script runs in < 5 seconds for VibeSafe repository
- [ ] Script can run as pre-commit hook or in CI
- [ ] Documentation explains what each validation checks and why

## Notes

**Validation Types:**

1. **YAML Frontmatter**:
   - All required fields present (id, title, status, created, etc.)
   - Field values are valid (status is one of allowed values)
   - Dates are properly formatted (YYYY-MM-DD)

2. **Cross-References**:
   - CIP references requirements that exist
   - Backlog references CIPs/requirements that exist
   - Requirements referenced by CIPs are marked appropriately

3. **WHAT vs HOW (Heuristic)**:
   - Warn if requirement contains implementation keywords
   - Suggest: "This looks like HOW - consider if it describes WHAT"
   - Not an error (heuristic), but helpful guidance

4. **Status Consistency**:
   - If requirement is "Implemented", at least one CIP should be "Implemented"
   - If all CIPs are "Closed", requirement should be "Validated"
   - Warnings, not hard failures

**False Positives OK**: Better to warn and let humans judge than miss actual issues.

**Dogfooding**: This requirement itself will be validated by the script we build!

**Status (2026-12-24)**: Stays Ready. CIP-0011 built `validate_vibesafe_structure.py`, which meets the cross-reference, required-field, feedback and speed criteria (0.54 s on VibeSafe). Five criteria remain open:
- *All component types*: CoE frontmatter is not validated.
- *WHAT vs HOW heuristic*: not built.
- *Status consistency*: not built. This is the check that would have flagged five Ready requirements listed by a Closed CIP.
- *Pre-commit or CI*: a manually installed pre-commit hook works only in VibeSafe's own repository, and no CI workflow runs the validator (`backlog/infrastructure/2026-12-24_validator-in-ci.md`).
- *Documentation*: the schema doc lists 6 checks, without reasons; the validator now runs about 14.

The remaining work needs its own CIP. CIP-0011 lists this requirement, but CIP-0011 is Closed.