---
created: '2026-01-03'
id: '0003'
last_updated: '2026-12-24'
priority: Medium
related_tenets:
- user-autonomy
- simplicity-of-use
stakeholders:
- developers
- vibesafe-users
status: Implemented
tags:
- guidance
- documentation
- user-autonomy
- pedagogy
title: Accessible Guidance Without Prescriptive Structure
---

# Requirement 0003: Accessible Guidance Without Prescriptive Structure

## Description

VibeSafe should provide helpful guidance and thinking tools for requirements discovery without forcing that guidance into user project structure. Users should be able to access help when stuck, but shouldn't be required to adopt complex frameworks or processes.

Guidance should be available as reference material—like a textbook or handbook—that users consult when needed. It should not appear as mandatory subdirectories, templates, or process steps in user projects. This respects user autonomy while providing support when requested.

The guidance should cover common challenges: identifying stakeholders, decomposing goals, mapping constraints, and other requirements thinking tools.

## Acceptance Criteria

- [x] Guidance materials are accessible and well-documented
- [x] Users can find help when stuck on requirements
- [x] Guidance is separate from user project structure
- [x] AI assistants can reference guidance when appropriate
- [x] Guidance doesn't create mandatory process or structure
- [x] Examples show how to apply thinking tools to real requirements
- [x] Users can ignore guidance without breaking their workflow

## Notes

**Design Principle**: Provide tools, not prescription.

**User Experience**:
- User creating requirements → Works in simple structure
- User gets stuck → "Not sure how to identify stakeholders"
- Cursor/AI → "Here's a thinking tool that might help: [link to guidance]"
- User reads guidance → Applies to their context
- User continues in simple structure (no new directories required)

**Guidance vs Structure**:
- **Good**: Reference documentation users consult
- **Bad**: Subdirectories users must populate
- **Good**: Optional thinking tools
- **Bad**: Mandatory process steps

**Status (2026-12-24)**: Implemented through CIP-0011. Two thinking tools, goal decomposition and stakeholder identification, live in `docs/source/patterns/` and are not installed into user projects. The requirements agent prompt and the installed `requirements/README.md` both link to the catalog on GitHub.

It is Implemented rather than Validated for two reasons:
- The description also names constraint mapping, which has no guide yet (`backlog/documentation/2026-12-24_constraint-mapping-pattern.md`).
- The built documentation site is not served, so the guidance is readable only as Markdown on GitHub (`backlog/infrastructure/2026-12-24_docs-site-not-published.md`).