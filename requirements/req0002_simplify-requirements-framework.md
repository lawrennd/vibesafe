---
created: '2026-01-03'
id: '0002'
last_updated: '2026-12-24'
priority: High
related_tenets:
  - simplicity-of-use
  - effortless-context-restoration
stakeholders:
- developers
- product-managers
- non-technical-users
status: Implemented
tags:
- requirements
- simplicity
- usability
- cognitive-load
title: Simple and Accessible Requirements Framework
---

# Requirement 0002: Simple and Accessible Requirements Framework

## Description

The requirements framework should be simple, intuitive, and require minimal cognitive load to use. Users should immediately understand where to create requirements and what format to use, without needing to study multiple subdirectories or process frameworks.

The framework should support both simple projects (flat structure) and complex projects (optional categorization) without prescribing unnecessary structure. Requirements should be easy to write, easy to read, and easy to connect to implementation (CIPs and backlog tasks).

Above all, the framework should align with VibeSafe's core principle: simplicity at all levels.

## Acceptance Criteria

- [ ] New users can create their first requirement in under 5 minutes
- [x] Directory structure is self-explanatory (no extensive documentation needed)
- [x] Simple projects can use flat structure without categorization overhead
- [x] Complex projects can optionally categorize without added complexity
- [x] Requirements format is concise (YAML + description + acceptance criteria)
- [x] Clear decision rules: requirement vs CIP vs backlog task
- [ ] Framework doesn't include unused subdirectories or structure
- [x] Migration path exists for projects using old framework

## Notes

**User Experience Goal**: 
"I need to document a requirement" → Create file in `requirements/` → Done.

**Simplicity Principles**:
- No framework subdirectories in user projects
- No prescribed process (discovery/refinement/validation phases)
- No multiple file types (templates, prompts, patterns, examples in user structure)
- Just requirements and optional categorization

**Relationship to Other Components**:
- Simple need → Requirement
- Need design thinking → CIP
- Ready to do → Backlog task

**Status (2026-12-24)**: Implemented through CIP-0011. A fresh install creates a flat `requirements/` containing only `README.md` and `requirement_template.md`, and `ai-requirements/` has a deprecation notice and migration guide.

Two criteria stay open:
- *Under 5 minutes*: this is a design target, not yet timed with a new user.
- *No unused structure*: the installer still writes a project README that points to `ai-requirements/`, and its offline fallback still creates that directory (`backlog/bugs/2026-12-24_installer-advertises-ai-requirements.md`).