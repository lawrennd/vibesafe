---
created: '2026-01-03'
id: '0007'
last_updated: '2026-12-24'
priority: High
related_tenets:
- simplicity-of-use
- user-autonomy
stakeholders:
- vibesafe-users
- existing-projects
status: Implemented
tags:
- installation
- updates
- migration
- backwards-compatibility
title: Automatic System Updates on Installation
---

# Requirement 0007: Automatic System Updates on Installation

## Description

When users install or update VibeSafe, system file changes should automatically propagate to their projects without breaking existing work. Users should get the latest templates, cursor rules, scripts, and documentation while preserving their actual content (requirements, CIPs, backlog tasks, tenets, code).

This follows the Clean Installation Philosophy tenet: "Every installation is a reinstallation. System files updated, user content preserved." The system should be smart enough to:
- Update templates and cursor rules to latest versions
- Migrate deprecated structures (e.g., ai-requirements/ → requirements/)
- Preserve all user-created content
- Provide clear communication about what changed

Users shouldn't need to manually update templates or cursor rules when VibeSafe evolves.

## Acceptance Criteria

- [x] Running install script updates all VibeSafe system files to latest versions
- [x] User content is never overwritten or deleted
- [x] Deprecated structures are detected, and users are notified and pointed to a migration guide
- [x] Installation is idempotent (safe to run multiple times)
- [ ] Clear messages explain what was updated and why
- [ ] Rollback is possible if an update fails
- [x] Deprecated structures are left intact until the user migrates them, so no metadata or relationships are lost
- [x] Post-install validation ensures nothing broken
- [x] Documentation explains what happens during install/update

## Notes

**Examples from CIP-0011**:

When users update VibeSafe after CIP-0011 implementation:
1. **Templates updated**: requirements, CIP, backlog templates get new YAML fields
2. **Cursor rules updated**: requirements_rule.mdc gets simplified version
3. **Structure migration**: ai-requirements/ content → requirements/ (if present)
4. **New scripts added**: project-summary, validation scripts
5. **User content untouched**: Their actual requirements, CIPs, tasks preserved

**What NOT to migrate automatically**:
- User's actual requirements files (they control format)
- User's specific customizations
- Project-specific configuration

**Philosophy Balance**:
- Aggressive: Update all system files
- Conservative: Preserve all user content
- Smart: Detect and migrate deprecated patterns
- Clear: Communicate what changed

This requirement ensures VibeSafe can evolve without abandoning existing users.

**Status (2026-12-24)**: Implemented. Tested on scratch projects: reinstalling kept the project README, user tenets and requirements, a custom rule, and user text in `CLAUDE.md` (fixed in PR #14), and a second reinstall changed nothing. The structure validator runs after each install.

The migration criteria were amended to match CIP-0011's decision: `ai-requirements/` is detected and left intact, with a pointer to the migration guide, rather than migrated automatically.

Two criteria stay open:
- *Messages*: the installer reports in general terms ("System files updated") and does not list what changed.
- *Rollback*: only pre-marker `CLAUDE.md` and `AGENTS.md` files are backed up (`*.pre-vibesafe-markers`).
