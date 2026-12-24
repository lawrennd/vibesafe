# VibeSafe Development Workflow

This document describes VibeSafe's development processes and how different components work together.

## Process: Component Statuses

**Implemented in:** [CIP-0011](../../cip/cip0011.md) - Simplify VibeSafe Component Management

### Overview

Each VibeSafe component answers one question, links only to the level above it, and carries a `status` in its YAML frontmatter:

- **Tenets** say WHY: the principles that guide decisions.
- **Requirements** say WHAT should be true, without saying how. A requirement lists the tenets that inform it in `related_tenets`.
- **CIPs** say HOW a requirement will be met. A CIP lists the requirements it implements in `related_requirements`.
- **Backlog tasks** are the DO: specific work that carries out a CIP. A task lists its CIP in `related_cips`.
- **CoEs** (Corrections of Error) sit outside the hierarchy. They examine a failure in it and spawn corrective tenets, requirements, CIPs or tasks.

Links point upwards only; tools such as `whats-next` work out the reverse direction ("which CIPs implement this requirement?") by querying.

```mermaid
flowchart LR
    T["Tenet (WHY)<br/>Active · Under Review · Archived"]
    R["Requirement (WHAT)<br/>Proposed · Ready · In Progress ·<br/>Implemented · Validated"]
    C["CIP (HOW)<br/>Proposed · Accepted · In Progress ·<br/>Implemented · Closed"]
    B["Backlog task (DO)<br/>Proposed · Ready · In Progress ·<br/>Completed"]
    E["CoE<br/>Open · Analysed · Closed"]
    R -- related_tenets --> T
    C -- related_requirements --> R
    B -- related_cips --> C
    E -. spawns .-> T & R & C & B
```

Requirements can also be Deferred or Rejected, CIPs Rejected or Deferred, and backlog tasks Abandoned. The structure validator rejects any other status value.

### Statuses and what `whats-next` suggests

| Component | Workflow | What `./whats-next` suggests |
|---|---|---|
| Tenet | Active → Under Review → Active or Archived | Review a tenet once `last_reviewed` plus `review_frequency` has passed; conclude an Under Review tenet. Archived tenets get no agent rule. |
| Requirement | Proposed → Ready → In Progress → Implemented → Validated | Write a CIP for a Ready requirement that no CIP lists; refine, defer or reject a Proposed or Ready requirement that no CIP lists after 90 days. |
| CIP | Proposed → Accepted → In Progress → Implemented → Closed | Review the first Proposed CIP (accept it, or is it really a requirement?); break an Accepted CIP into backlog tasks; continue an In Progress CIP; verify an Implemented CIP and consider closing it; compress a Closed CIP whose `compressed` is false. |
| Backlog task | Proposed → Ready → In Progress → Completed | Continue the first In Progress task; address up to two High priority tasks. Completed and Abandoned tasks are not listed. |
| CoE | Open → Analysed → Closed | Create follow-up outputs for an Open CoE (shown first); close an Analysed CoE once its follow-ups are done. |

### Keeping statuses in step

Statuses move together, but by human decision rather than automatically:

| Requirement | CIP | Backlog tasks |
|---|---|---|
| Proposed or Ready | Proposed | none yet |
| In Progress | Accepted or In Progress | created when the CIP is Accepted, then In Progress |
| Implemented | Implemented | Completed |
| Validated | Closed | Completed |

A CIP moves to Implemented when its tasks are complete and tests pass, and to Closed once a human has verified the result. Each transition is a natural pause for human review (see [CIP README](../../cip/README.md) and the CIP agent prompt).

**See also:**
- [Requirements README](../../requirements/README.md) - WHAT vs HOW vs DO, with a decision guide
- [YAML Frontmatter Schema](yaml_frontmatter_schema.md) - Fields and allowed values for every component
- [What's Next Script](whats_next_script.md) - Tenet health, requirement coverage and next steps
- [Tenet README](../../tenets/README.md#reviewing-tenets) - Reviewing tenets

---

## Process: Tenet Creation and Evolution

**Implemented in:** [CIP-0007](../../cip/cip0007.md) - Documentation and Implementation as a Unified Whole

### Overview

VibeSafe tenets can evolve over time as we learn from practice. The process for creating or evolving a tenet involves:

1. **Identification**: Recognize a pattern that emerges from development
2. **Proposal**: Create a CIP to propose the new or evolved tenet
3. **Implementation**: Create the tenet file in `tenets/vibesafe/`
4. **Integration**: Update related documentation to reference the tenet

### Example: Documentation and Implementation as Unified Whole

Originally, VibeSafe had separate tenets for "documentation-first" and "self-documentation". Through CIP-0007, these were unified into a single, more comprehensive tenet: **"Documentation and Implementation as a Unified Whole"**.

**Key insight**: Documentation and implementation are not separate concerns but interdependent parts of a unified system. Documentation guides implementation; implementation validates documentation.

**Quote**: *"Document to guide implementation; implement to validate documentation."*

This tenet now informs how we approach all VibeSafe development:
- CIPs define expected behaviors before implementation
- Code uses self-explanatory naming and structure
- Tests validate documented behaviors
- When documentation changes, implementation follows (and vice versa)

**See also:**
- [Tenet file](../../tenets/vibesafe/documentation-implementation-unified.md)
- [CIP-0007 details](../../cip/cip0007.md) - Full rationale and implementation history

---

## Process: Documentation Compression

**Implemented in:** [CIP-0013](../../cip/cip0013.md) - Documentation Compression Stage

### Overview

After CIPs are closed (implementation complete and verified), their key decisions should be compressed into formal documentation. This prevents users from needing to read 50+ closed CIPs to understand current architecture.

**Workflow**: WHY → WHAT → HOW → DO → **DOCUMENT**

The DOCUMENT stage extracts:
- **WHAT** was built
- Essential **WHY** (rationale)
- Architecture patterns
- Usage examples

### Compression Process

1. CIP closes (status: Closed, compressed: false)
2. Review CIP for key decisions
3. Extract essential information
4. Update formal documentation:
   - Infrastructure CIPs → `docs/source/architecture.md`
   - Feature CIPs → `docs/source/features.md`
   - Process CIPs → `docs/source/workflow.md` (this file)
5. Add traceability link to CIP
6. Set `compressed: true` in CIP frontmatter

### When to Compress

- After CIP is closed and validated
- During batch compression (3+ CIPs closed within 7 days)
- Run `./whats-next --compression-check` to see candidates

**See also:**
- [Compression Guide](compression-guide.md) - Detailed compression workflow
- [CIP-0013 details](../../cip/cip0013.md) - Full compression system design
- [REQ-000E](../../requirements/req000E_documentation-synchronization.md) - Documentation synchronization requirement

---

## Process: CIP Work Branches and Worktrees

**Implemented in:** [CIP-001C](../../cip/cip001C.md) - CIP-Owned Work Branches for Concurrent Agent Work

### Overview

Concurrent sessions on one repository make the CIP file the most likely source of merge conflicts: status ticks, implementation notes and design changes all land in `cip/cipXXXX.md`. VibeSafe resolves this by splitting the CIP into two copies with different jobs:

- **Landmark.** On the default branch, the accepted CIP is a frozen record of what was envisaged. Other work does not touch it.
- **Living document.** On the CIP's work branch, the CIP, its backlog tasks and the code change together.

The field is optional and encouraged. Projects that do not set `branch` keep the previous behaviour.

### Lifecycle

1. **Proposed.** Commit the CIP to the default branch. The commit records the CIP and locks its number once pushed; it does not change the status.
2. **Accepted.** The human author sets `status: Accepted` and `branch: cipXXXX-short-slug` in one commit on the default branch. That commit is the freeze point.
3. **Fork.** Create the work branch (or a git worktree of it) from the freeze commit.
4. **Work.** Create backlog tasks, update the CIP and write code on the work branch only.
5. **Integrate.** When the default branch moves, merge it into the work branch. Do not rebase unless the author asks.
6. **Return.** A pull request, opened only when the author asks, brings the living CIP, tasks and code onto the default branch and replaces the frozen copy.

After the freeze, edit the default-branch copy only to mark it Rejected or Deferred, to set `blocked_by` or `superseded_by`, to correct the branch name, or to renumber it after a collision.

### Where files go

| Change | Route |
|---|---|
| Proposed CIP, acceptance commit, requirements, CoEs, deferred or standalone backlog tasks | Direct commit to the default branch |
| Implementation, tests, living CIP updates | Pull request from the work branch |
| Releases | Pull request or release branch |

### Locking a CIP number

A commit locks a CIP number only when it reaches the shared remote. Fetch before choosing a number, and ask the human whether to push after the Proposed and acceptance commits. If two CIPs collide, the one published first keeps the number and the other is renumbered, with a note under its title giving the old number. `./whats-next` reminds you of unpushed CIP commits, and the validator warns when a local CIP shares a number with a different CIP on `origin/<default>` (see [What's Next Script](whats_next_script.md)).

### Session hygiene

At the start of a session, fetch and compare the default branch with its remote, confirm the working tree is clean (never discard uncommitted work to get there), and move to the CIP's work branch or worktree. A fresh worktree has no gitignored install artifacts, so run the installer or link the main checkout's `.venv-vibesafe`; the pre-commit hook looks in the main checkout's directory before falling back to Poetry or the system Python. At the end, commit what is intended, return the main checkout to the default branch, and remove merged worktrees and branches.

**See also:**
- [CIP-001C](../../cip/cip001C.md) - Full design, alternatives considered and dogfooding notes
- [Correction of Error: two CIPs numbered 001B](../../coe/2026-12-23_cip-number-collision.md) - Why the number-locking rules exist
- [REQ-0012](../../requirements/req0012_concurrent-cip-work-branches.md) - Concurrent CIP work without silent collision

---

## Process: Human-AI Collaboration Patterns

**Implemented in:** [CIP-0008](../../cip/cip0008.md) - Unified Philosophy and New Tenets

### Overview

VibeSafe's approach to human-AI collaboration is grounded in research on how humans and AI systems can effectively work together. CIP-0008 formalized this through new tenets and documented patterns.

### New Tenets Created

1. **Shared Information Landmarks**: Creates explicit "information landmarks" (CIPs, tenets, directory structures) that serve as fixed reference points for both humans and AI

2. **Information Exploration Patterns**: Supports different patterns of navigation - from detailed focus on specific improvements to broader conceptual understanding

**Key insight**: Reliable collaboration between humans and AI requires shared reference points and flexible exploration patterns, similar to how human visual attention works.

### The Breadcrumbs Pattern

Through development, an emergent pattern was recognized: leaving explicit traces of thinking through CIPs, tenets, and documentation. This creates a navigable trail that both humans and AI can follow to understand rationale and context.

**Examples**:
- CIPs that document HOW (implementation approach) with rationale linking to WHY (tenets)
- Requirements that document WHAT (desired outcomes) tracing back to WHY (tenets)
- Backlog tasks that document DO (specific work) linking to HOW (CIPs)
- Documentation that links throughout (showing the full WHY→WHAT→HOW→DO hierarchy)

**Impact**: Makes VibeSafe self-documenting and enables effective context restoration for both humans and AI assistants.

**See also:**
- [Shared Information Landmarks tenet](../../tenets/vibesafe/shared-information-landmarks.md)
- [Information Exploration Patterns tenet](../../tenets/vibesafe/information-exploration-patterns.md)
- [CIP-0008 details](../../cip/cip0008.md) - Full rationale and research foundations

---

## Process: AI-Assisted Requirements Gathering

**Implemented in:** [CIP-0009](../../cip/cip0009.md) - Requirements Conversation Framework

**Superseded by:** [CIP-0011](../../cip/cip0011.md). The `ai-requirements/` framework described here is deprecated in favour of the flat `requirements/` directory; its patterns live on as optional [thinking patterns](patterns/README.md). See [Migrating from `ai-requirements/`](#migrating-from-ai-requirements) below.

### Overview

VibeSafe provided a structured framework for AI-assisted requirements gathering through conversation patterns and stage-specific prompts. Located in `templates/ai-requirements/`, this framework helped teams articulate and refine requirements through guided conversations with AI assistants.

### Four Stages

1. **Discovery**: Initial requirements identification through open conversation
2. **Refinement**: Clarifying and detailing requirements
3. **Validation**: Ensuring requirements are clear, testable, and complete
4. **Testing**: Defining acceptance criteria and test strategies

### Conversation Patterns

**Stakeholder Identification**: Systematically identify who is affected by requirements  
**Goal Decomposition**: Break high-level goals into concrete, actionable requirements

### Integration with VibeSafe

- Requirements link to tenets (WHY) via `related_tenets` field
- CIPs reference requirements (HOW implements WHAT)  
- Backlog tasks reference CIPs (DO executes HOW)
- Status synchronization across all levels

**Key insight**: AI assistants excel at helping humans articulate implicit knowledge through structured conversation, making requirements more explicit and actionable.

**See also:**
- [AI-Requirements Framework](../../templates/ai-requirements/README.md) - Full framework documentation
- [CIP-0009 details](../../cip/cip0009.md) - Implementation history and rationale

### Migrating from `ai-requirements/`

Projects installed before CIP-0011 may have an `ai-requirements/` directory. Reinstalling VibeSafe creates `requirements/` alongside it and leaves `ai-requirements/` untouched, so migration is manual and can happen when convenient:

1. **Find your own requirements.** Ignore the framework's files (prompts, patterns, integrations, examples, guidance); keep the documents that state what your project needs.
2. **Create one file per requirement** as `requirements/reqXXXX_short-name.md` (four hex digits), starting from `templates/requirements/requirement_template.md`. Fill in the frontmatter: `id`, `title`, `status`, `priority`, `created`, `last_updated`.
3. **Keep the requirement to WHAT.** Move any implementation detail into a CIP; the decision guide in `requirements/README.md` helps.
4. **Link upwards only.** Add `related_tenets` for the principles that inform each requirement, and drop any `related_cips` or `related_backlog` fields. Instead, add the requirement's id to `related_requirements` in the CIPs that implement it.
5. **Validate** with `./scripts/validate_vibesafe_structure.py`, then run `./whats-next` to see requirement coverage, including Ready requirements that no CIP yet implements.
6. **Remove `ai-requirements/`** once nothing references it. The goal decomposition and stakeholder identification patterns remain available as [thinking patterns](patterns/README.md).

---

*Last updated: 2026-12-24*
*This file is part of the VibeSafe formal documentation system.*

