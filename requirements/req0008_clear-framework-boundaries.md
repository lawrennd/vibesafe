---
created: '2026-01-03'
id: 0008
last_updated: '2026-12-24'
priority: High
related_tenets:
- user-autonomy
stakeholders:
- vibesafe-users
- developers
- ai-assistants
status: Implemented
tags:
- user-experience
- clarity
- namespace
- autonomy
title: Clear Boundaries Between Framework and User Content
---

# Requirement 0008: Clear Boundaries Between Framework and User Content

## Description

Users should be able to clearly distinguish between VibeSafe framework internals and their own project content. While VibeSafe dogfoods its own framework (using CIPs, requirements, tenets), this should never confuse or impose on user projects. Clear boundaries enable users to maintain full control over their namespace and allow VibeSafe to evolve without breaking user projects.

Users should know:
- What files/directories belong to VibeSafe vs their project
- What naming patterns are framework vs user-controlled
- What concepts are VibeSafe-specific vs their own
- What gets updated by VibeSafe vs what they control

This clarity protects user autonomy and reduces cognitive load.

## Acceptance Criteria

- [x] VibeSafe's internal resources use distinct names that don't collide with user conventions
- [x] Framework concepts use different terminology than user concepts when deployed
- [x] Documentation clearly explains what's VibeSafe framework vs user content
- [ ] Installation preserves user content while updating system files
- [x] Users can easily identify which files are theirs vs VibeSafe's
- [x] VibeSafe's dogfooding (its own CIPs, requirements) stays separate from user projects
- [x] Namespace collisions are prevented through naming conventions

## Notes

**Examples of Clear Boundaries:**

1. **Virtual Environments**:
   - VibeSafe: `.venv-vibesafe/`
   - User: `.venv/` (their choice)
   - No collision, clear separation

2. **Tenets**:
   - In VibeSafe repo: `tenets/vibesafe/` (VibeSafe's tenets), which become agent rules only in VibeSafe's own repository
   - In user projects: VibeSafe's tenets are not installed; framework guidance arrives as per-component prompts (`cip`, `backlog`, `requirements`, `tenets`, `vibesafe_general`)
   - User's own: `tenets/projectname/` (their tenets), generated into `project_tenet_*` rules
   - Clear distinction when deployed (a separate "principles" packaging was considered and dropped in CIP-0011's 2026-12-24 amendment)

3. **Tools**:
   - `combine_tenets.py` turns a project's own tenets into rules, in VibeSafe and in user projects alike
   - `whats-next` and the structure validator are framework tools that read user content but never rewrite it

4. **File Classification**:
   - System files: Templates, scripts, generated files
   - User content: Their requirements, CIPs, backlog, code
   - Documented clearly in README, cursor rules

**Why This Matters:**
- **User Autonomy**: Users control their namespace
- **Simplicity**: Clear boundaries reduce confusion
- **Evolution**: VibeSafe can evolve without breaking user projects
- **Trust**: Users trust VibeSafe won't overwrite their work

**Related:**
- WHY: user-autonomy tenet (respect users' freedom)
- HOW: CIP-0011 implements through namespace separation, naming conventions

**Validation (2026-12-24)**: Not validated; reverted to Implemented.
- *Installation preserves user content* is not met: the installer still overwrites user-written `CLAUDE.md`, `AGENTS.md` and Copilot instructions (`backlog/bugs/2026-12-23_installer-overwrites-claude-agents-md.md`, In Progress).
- *Namespace collisions* are only partly prevented: generated rules whose source no longer exists (for example a `project_tenet_*.mdc` with no tenet, or the retired `requirements_rule.*`) survive reinstall and load into agent context as "Unknown" tenets (`backlog/bugs/2026-12-24_orphaned-generated-rules.md`).

Re-validate when both bugs are Completed.