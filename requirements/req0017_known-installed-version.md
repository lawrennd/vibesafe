---
id: "0017"
title: "Users Can Install a Known VibeSafe Version and See Which Version They Have"
status: "Proposed"
priority: "High"
created: "2026-12-25"
last_updated: "2026-12-25"
related_tenets:
  - user-autonomy
  - simplicity-of-use
  - effortless-context-restoration
  - shared-information-landmarks
stakeholders:
  - vibesafe-users
  - project-maintainers
  - ai-assistants
tags:
  - installation
  - versioning
  - releases
---

# REQ-0017: Users Can Install a Known VibeSafe Version and See Which Version They Have

> **Remember**: Requirements describe **WHAT** should be true (outcomes), not HOW to achieve it.

## Description

A VibeSafe installation should correspond to an identifiable release. A user, or an AI assistant restoring context, should be able to tell which VibeSafe version a project has installed, choose a specific version when installing or updating, and know whether a newer release exists.

Today every install takes whatever is on VibeSafe's default branch at that moment, and nothing in the project records what was installed. Two projects installed a week apart can differ without anyone being able to say how, and a regression on the default branch reaches every new install at once.

Releases should be deliberate, human-authorised events with a stated version number and a summary of what changed, so users can decide when to update.

**Why this matters**: *User autonomy*: users choose when to take changes. *Simplicity*: the default install stays one command. *Effortless context restoration*: the installed version is visible without investigation. *Shared information landmarks*: a release is a fixed reference point for bug reports, docs and CIPs.

**Who benefits**: users updating existing projects; maintainers triaging reports ("which version?"); AI assistants judging whether project guidance is current.

## Acceptance Criteria

- [ ] The default one-command install still works and installs a stated, identifiable version
- [ ] Users can install or update to a specific release, or deliberately to the latest unreleased development state
- [ ] An installed project records which VibeSafe version it has, and that record survives reinstall
- [ ] Project status shows the installed version
- [ ] VibeSafe states its own version in one authoritative place, and published releases match it
- [ ] Each release has a version number and human-readable notes on what changed
- [ ] Releases are created only with explicit human authorisation (REQ-0013)
- [ ] Installing an unknown version fails clearly, without changing the project

## Notes

- Out of scope: automatic updates, and blocking installs of older versions.
- Telling users a newer release exists must not need network access during ordinary status checks, or must be optional (see REQ-0005 on speed).
- Projects installed before versioning existed should be handled sensibly, for example reported as "unknown version".

## References

- **Related Tenets**: user-autonomy, simplicity-of-use, effortless-context-restoration, shared-information-landmarks
- **Related Requirements**: REQ-0007 (Automatic System Updates on Installation), REQ-0013 (Human Authorisation for Outward-Facing Agent Actions), REQ-0005 (Clear Understanding of Project Status)

## Progress Updates

### 2026-12-25
Requirement created at Proposed status. While preparing the first tag (v0.2.0), we found that the installer always clones the default branch, records no version, and that the version string is duplicated in `pyproject.toml` (twice) and `docs/source/conf.py`.
