---
id: "2026-12-23_installer-overwrites-claude-agents-md"
title: "Installer overwrites user-written CLAUDE.md, AGENTS.md and Copilot instructions"
status: "Completed"
github_prs: [14]
priority: "High"
created: "2026-12-23"
last_updated: "2026-12-24"
category: "bugs"
related_cips: ["000E", "0012"]
owner: "Neil Lawrence"
dependencies: []
tags:
- backlog
- bugs
- installation
- ai-assistants
---

# Task: Installer overwrites user-written CLAUDE.md, AGENTS.md and Copilot instructions

## Description

`scripts/install-minimal.sh` generates `CLAUDE.md`, `AGENTS.md` and
`.github/copilot-instructions.md` by truncating the target file. A project that
already has its own version loses it without warning or backup. This happens on a
default install, because the default platform is `all`.

The installer also adds these files to `.gitignore`, so a file that was never
committed cannot be recovered from git.

This contradicts CIP-000E (user content is always preserved). The existing test
"Platform generation preserves existing user content" covers only `README.md`
and `cip/cip0001.md`.

**To reproduce**: write any text to `CLAUDE.md` in a project, run the installer,
and the text is gone.

## Acceptance Criteria

- [x] Content outside the VibeSafe section survives install and reinstall
- [x] Reinstalling updates the VibeSafe section in place, without duplicating it
- [x] Files generated before the markers existed are backed up, then replaced
- [x] Damaged markers cause a warning and leave the file unchanged
- [x] Symlinked (`CLAUDE.md` -> `AGENTS.md`) and CRLF files are handled
- [x] Tests cover all three files and fail against the old installer
- [x] Fix reviewed and merged (PR #14, 2026-12-23)

## Implementation Notes

Generated text goes between `BEGIN`/`END VIBESAFE MANAGED SECTION` HTML comments,
written by `write_managed_section()`. In an existing file the section is appended,
so the user's own instructions come first.

A pre-marker file is recognised by its generated first line. It may contain later
edits, so it is copied to `<name>.pre-vibesafe-markers` before being replaced.

**Not changed here**: the files are still added to `.gitignore`. A project whose
`CLAUDE.md` is not yet tracked must use `git add -f` to commit it. CIP-001B
proposes the longer-term answer.

## Related

- CIP: 000E (Clean Installation Philosophy), 0012 (Framework Independence)
- Follow-up: CIP-001B

## Progress Updates

### 2026-12-23

Found while reviewing Claude Code and Codex support. Fix and six tests written on
branch `cip001b-claude-codex-setup`; the full installer suite passes (52 tests).

### 2026-12-24

Completed: the fix merged in PR #14 on 2026-12-23. Re-tested on a scratch project: user text in `CLAUDE.md` survives reinstall, with VibeSafe content in the managed section.
