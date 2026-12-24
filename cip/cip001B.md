---
author: "Neil Lawrence"
created: "2026-12-23"
id: "001B"
last_updated: "2026-12-23"
status: "Proposed"
github_prs: [14]
compressed: false
related_requirements:
  - "000B"  # AI Access to Project Tenets
  - "000C"  # AI Assistant Framework Independence
related_cips:
  - "0010"  # Tenets to Cursor rules
  - "0012"  # AI Assistant Framework Independence
  - "0018"  # Global Claude Code context file
tags:
- cip
- ai-assistants
- claude-code
- codex
- installation
title: "Native Claude Code and Codex Setup"
---

# CIP-001B: Native Claude Code and Codex Setup

> **Note**: CIPs describe HOW to achieve requirements (WHAT).
> Use `related_requirements` to link to the requirements this CIP implements.

## Status

- [x] Proposed - Initial idea documented
- [ ] Accepted - Approved, ready to start work
- [ ] In Progress - Actively being implemented
- [ ] Implemented - Work complete, awaiting verification
- [ ] Closed - Verified and complete
- [ ] Rejected - Will not be implemented (add reason, use superseded_by if replaced)
- [ ] Deferred - Postponed (use blocked_by field to indicate blocker)

## Summary

CIP-0012 gave every assistant the same content, but Claude Code and Codex receive
it as one 54 KB file each. This CIP splits that content the way each tool expects:
a short core that is always loaded, and component guidance (CIPs, backlog,
requirements, tenets, CoE) that loads when it is needed. It also delivers project
tenets to Claude Code and Codex, which currently get none.

`templates/prompts/` remains the single source of truth.

## Motivation

Measured on 2026-12-23 by installing into an empty project:

1. **Codex loses guidance.** `AGENTS.md` is 54,215 bytes. Codex reads 32 KiB of
   project instructions by default, so the end of the CIP guidance and all of the
   CoE, requirements and tenets guidance is cut.
2. **Claude Code is overloaded.** `CLAUDE.md` is 1,512 lines, all loaded in every
   session. Anthropic recommends under 200 lines per file.
3. **Tenets reach only Cursor.** `generate_tenet_ai_prompts()` skips other
   platforms, yet prints "AI prompts generated from project tenets for claude".
   This leaves REQ-000B unmet for Claude Code and Codex.
4. **Cursor's path scoping has no effect.** Component rules set both `globs` and
   `alwaysApply: true`. Cursor ignores `globs` in that case, so every rule is
   always loaded.
5. **Tenet conversion has its own faults.** It reads `**Title**:` from the body,
   but the current tenet template puts the title in frontmatter, so such tenets
   are titled "Unknown". It converts `tenet_template.md` as if it were a tenet.
   It never refreshes a rule that already exists, so edited tenets go stale.

CIP-0012 chose combined files because Claude Code had no path-specific
instructions at the time. It now has them, in `.claude/rules/`.

## Detailed Description

### Target layout

| Assistant | Always loaded | Loaded when needed |
|---|---|---|
| Claude Code | `.claude/rules/vibesafe/core.md`, `project-tenets.md` | `.claude/rules/vibesafe/{cip,backlog,requirements,tenets,coe}.md` with `paths:` |
| Codex | Marked section in `AGENTS.md`: core and project tenets | `.agents/skills/vibesafe-{cip,backlog,requirements,tenets,coe}/SKILL.md` |
| Cursor | Core rules and project tenets, as now | Component rules with `alwaysApply: false` and `globs` |
| Copilot | Unchanged | Unchanged (see Out of scope) |

### Claude Code

Rules without `paths:` load at session start. Rules with `paths:` load when Claude
reads, writes or edits a matching file:

```markdown
---
paths:
  - "cip/**/*.md"
---
```

The generator is nearly the same as `generate_cursor_rules()`.

Path-scoped rules do not load while Claude is only discussing a CIP and has opened
no file in `cip/`. The core therefore needs one line per component saying what it
is for and which directory it uses.

**VibeSafe would stop writing to `CLAUDE.md`.** The file becomes entirely the
user's, and the generated files sit in a directory of their own.

### Codex

Codex has no path-scoped rules. Nested `AGENTS.md` files load only between the
repository root and the directory where Codex starts, so `cip/AGENTS.md` would be
missed by a session started at the root.

Skills are the closest match: Codex sees each skill's name and description, and
loads the body when the skill is chosen. Each `SKILL.md` is the existing component
prompt with `name` and `description` frontmatter.

`AGENTS.md` must be shared with the user, so it keeps the marked section
introduced by the overwrite fix (backlog
`2026-12-23_installer-overwrites-claude-agents-md`).

### The core

The three always-apply prompts total about 16 KB. They need trimming to a core of
at most 150 lines and 8 KiB: working practices, the component map, and how to run
`whats-next`. Longer examples move to the component prompts or existing docs.
This is the main editorial work in the CIP.

### Project tenets

All assistants get the title, description and quote of each active tenet.
Examples, counter-examples and conflicts stay in the tenet file, which is linked.
The converter reads frontmatter first and the older body format second, skips the
template, and always regenerates its own output.

### Decisions to confirm at acceptance

1. **Who owns `CLAUDE.md`?**
   Proposed: the user. *Alternative*: a short `CLAUDE.md` importing `AGENTS.md`.
   That avoids duplication, but it edits a user file and does not work for a
   Claude-only install, which has no `AGENTS.md`. *Cost of the proposal*: Claude
   Code reads `AGENTS.md` when a project has no `CLAUDE.md`, so the core would
   load twice there.
2. **Should generated files be gitignored?**
   Proposed: ignore the files VibeSafe fully owns (`.claude/rules/vibesafe/`,
   `.agents/skills/vibesafe-*/`) and stop ignoring `CLAUDE.md` and `AGENTS.md`,
   which can hold user content. *Cost*: the marked section of `AGENTS.md` would
   appear in diffs after an upgrade, in tension with REQ-000A.
3. **Skills or plain pointers for Codex?**
   Proposed: skills. *Alternative*: tell Codex to read `cip/README.md` and
   similar. That is simpler, but those files are much thinner than the prompts,
   which are not installed in user projects.
4. **Should Cursor's component rules really become path-scoped?**
   Proposed: yes, as CIP-0012 intended. *Cost*: Cursor users will see component
   guidance less often than today.

### Out of scope

- The global `~/.claude/CLAUDE.md` (CIP-0018)
- Path-specific Copilot instructions, which could follow the same pattern later

## Implementation Plan

1. **Tenet conversion**: fix the faults above; add output for each platform; stop
   reporting success when nothing was generated.
2. **Core prompt**: trim and merge the always-apply prompts.
3. **Claude Code**: generate `.claude/rules/vibesafe/`; stop generating `CLAUDE.md`.
4. **Codex**: generate the skills; reduce the `AGENTS.md` section to the core and
   tenets.
5. **Cursor**: set `alwaysApply: false` on component rules.
6. **Migration, gitignore and docs**: see below; update the README and
   `docs/source/architecture.md`.

Create one backlog task per step when this CIP is accepted.

## Backward Compatibility

- **`CLAUDE.md` from an earlier install**: remove the marked section, and delete
  the file only if nothing else is left. Files from before the markers are backed
  up first, as the overwrite fix already does.
- **`AGENTS.md`**: the marked section is replaced in place.
- **`.gitignore`**: existing projects already list `CLAUDE.md` and `AGENTS.md`.
  Remove those lines only from the block VibeSafe added.
- **`VIBESAFE_PLATFORM`**: same values and same default.
- **Older tools**: Claude Code versions without `.claude/rules/` would lose the
  VibeSafe guidance. The README should state the minimum version.

## Testing Strategy

Automated, in `scripts/test/install-test.bats` and `tests/`:

- Each platform setting generates its own files and no others
- The VibeSafe section of `AGENTS.md` stays under 16 KiB with sample tenets, which
  leaves half of the Codex limit for the user
- The Claude Code core stays under 150 lines
- Every file in `context-specific/` produces a Claude rule, a Codex skill and a
  Cursor rule. This guards against a repeat of CoE
  `2026-10-04_missing-agent-prompt-integration`
- A test tenet appears in the output for each platform, and edits to it are
  picked up on reinstall
- Migration keeps user content in `CLAUDE.md`
- CIP-0012 tests that expect combined files are updated

Manual, once per assistant: start a session at the repository root, ask it to
create a CIP, and check that it follows the CIP guidance.

## Related Requirements

- [REQ-000B: AI Access to Project Tenets](../requirements/req000B_ai-access-to-project-tenets.md)
- [REQ-000C: AI Assistant Framework Independence](../requirements/req000C_ai-assistant-framework-independence.md)

## Implementation Status

- [ ] Decisions 1-4 confirmed
- [ ] Tenet conversion fixed and extended to all platforms
- [ ] Core prompt trimmed
- [ ] Claude Code rules generated
- [ ] Codex skills and shorter `AGENTS.md` section generated
- [ ] Cursor component rules path-scoped
- [ ] Migration, gitignore and documentation updated
- [ ] Manual check completed with Claude Code, Codex and Cursor

## References

- [Claude Code: memory and rules](https://code.claude.com/docs/en/memory)
- [Codex: AGENTS.md](https://developers.openai.com/codex/guides/agents-md)
- [Codex: customization and skills](https://developers.openai.com/codex/concepts/customization)
- [Cursor: rules](https://cursor.com/docs/context/rules)
