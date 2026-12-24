# Vibesafe Tenets

*Generated on 2026-12-24*

This document combines all individual tenet files from the project.

---
id: "documentation-as-code"
title: "Documentation and Implementation as a Unified Whole"
status: "Active"
created: "2025-05-05"
last_reviewed: "2026-01-03"
review_frequency: "Annual"
conflicts_with: []
tags:
  - documentation
  - code-quality
  - maintainability
---

## Tenet: documentation-as-code

**Title**: Documentation and Implementation as a Unified Whole

**Description**: Documentation and implementation should be treated as a unified, interdependent system rather than separate concerns. Documentation guides implementation by establishing clear goals and expectations, while implementation embodies and validates that documentation through self-documenting design. This bidirectional relationship ensures that our systems remain understandable, accurate, and maintainable.

**Quote**: *"Document to guide implementation; implement to validate documentation."*

**Examples**:
- Writing CIPs that define expected behaviors, then implementing systems that inherently demonstrate those behaviors
- API documentation that defines interfaces, paired with code that uses clear naming and structure matching the documentation
- Directory structures that follow the same organization described in documentation
- Configuration options with names that directly reflect their documented purpose
- Environment variables that document their purpose through their naming
- Tests that serve as working examples of documented behaviors

**Counter-examples**:
- Documentation that describes one behavior while code implements another
- Hard-coded magic values that require separate explanation
- Systems that can only be understood by reading extensive external documentation
- Adding features without updating both implementation and documentation
- Implementation that requires documentation to be understandable

**Practices**:
- Begin with documentation to establish design intent
- Structure implementation to mirror and embody that documentation
- When changing code, update documentation simultaneously
- When changing documentation, ensure implementation reflects the changes
- Use self-explanatory names, structures, and organization in code
- Test against documented behaviors rather than implementation details

**Conflicts**:
- May appear to slow initial development by requiring both clear documentation and self-documenting code
- Resolution: The investment pays off through reduced maintenance burden and fewer misunderstandings

**Version**: 1.0 (2025-05-05) 

---
id: "effortless-context-restoration"
title: "Effortless Context Restoration"
status: "Active"
created: "2026-01-09"
last_reviewed: "2026-01-09"
review_frequency: "Annual"
conflicts_with: ["user-autonomy", "simplicity-of-use"]
tags:
  - cognitive-load
  - workflow
  - developer-experience
  - status-tracking
  - context-switching
---

# Project Tenet: Effortless Context Restoration

## Description

Software development work is intermittent—developers context-switch between projects, return after days or weeks away, and often juggle multiple codebases simultaneously. VibeSafe must enable developers to **quickly understand project state and make informed decisions** without requiring them to remember previous context or reconstruct where they left off.

This tenet recognizes that cognitive load is the enemy of progress, but **agency is essential**. VibeSafe should reduce the mental burden of tracking state while keeping developers firmly in control of all decisions.

Developers should not need to:
- Remember which CIPs are in progress
- Recall which backlog tasks are ready to work on
- Reconstruct what requirements need attention
- Figure out which files are missing YAML frontmatter
- Remember what branch they're on or what they last committed
- Manually track relationships between requirements, CIPs, and backlog tasks

Instead, VibeSafe's `./whats-next` tool answers three questions instantly:
1. **Where am I?** (Git status, current branch, recent commits)
2. **What's missing?** (Files needing frontmatter, incomplete documentation)
3. **What's next?** (Prioritized recommendations—developer decides what to do)

**Critical distinction**: VibeSafe **informs and suggests**, it never **decides or acts** without explicit developer command. Every action requires developer initiation. The goal is effortless context restoration so developers can make quick, confident decisions—not to automate away their agency.

This is fundamentally about respecting that software development competes with work, meetings, other projects, and life. A system that requires sustained focus and perfect memory will fail; a system that enables quick, informed decision-making will succeed.

## Quote

*"The system remembers, so you don't have to—but you're always in control."*

## Examples

### Good: Single Command Status Check

```bash
# Developer returns after 2 weeks away
./whats-next

📋 Requirements Status
  Total: 16 requirements
  Implemented: 8
  In Progress: 4 (REQ-0005, REQ-0006, REQ-000D, REQ-000F)
  Ready: 4

🎯 CIP Status
  Accepted: 2 CIPs ready for implementation
  In Progress: 3 CIPs
  Proposed: 1 CIP needs review

📝 Backlog Status
  In Progress: 5 tasks
  Ready: 12 tasks

🔄 Git Status
  Branch: cip0012-validation-improvements
  Uncommitted: 2 files modified
  Last commit: "Add YAML validation for tenets" (2 weeks ago)
```

**Developer immediately knows**: What's in flight, what needs attention, where they left off.  
**Developer decides**: Continue CIP-0012? Switch to ready backlog task? Review proposed CIP? Their call.

### Good: Progressive Disclosure

```bash
# Quick overview
./whats-next --quiet

# Detailed breakdown if needed
./whats-next

# Specific component focus
./whats-next --cip-only
./whats-next --requirements-only
```

**Developer controls detail level** based on how much they remember.

### Good: Clear Next Actions

```bash
./whats-next

📌 Recommended Next Steps:
  1. Review proposed CIP-0013 (compression improvements)
  2. Complete in-progress task: 2026-01-08_validation-improvements
  3. Add YAML frontmatter to 3 files:
     - cip/cip0012.md
     - backlog/features/2026-01-05_new-feature.md
     - requirements/req0010_example.md
```

**Developer has exact next steps** without analysis paralysis.

### Good: Relationship Tracking

```bash
# Developer doesn't need to remember which CIPs implement which requirements
./whats-next --requirements-only

REQ-0005 (In Progress): Clear Understanding of Project Status
  Implemented by: CIP-0009 (whats-next script)
  Backlog tasks: 2 in progress, 1 completed

REQ-000D (Ready): CIPs as Self-Contained Design Documents
  Not yet implemented
  Action: Create CIP to address this requirement
```

**System shows**: Requirements coverage without manual tracking.

### Good: AI Assistant Context

When an AI assistant starts a session, it runs `./whats-next` to understand:
- Current branch and uncommitted work
- Which CIPs are active
- Which requirements need attention
- Priority backlog tasks

**AI can immediately provide relevant assistance** without asking "what are you working on?"

## Counter-examples

### Bad: Requires Memory

```bash
# ❌ No automated status view
ls cip/
# Developer must manually read files to understand status
```

**Problem**: Forces developers to reconstruct state manually.

### Bad: Hidden State

```bash
# ❌ No way to see requirements coverage
cat requirements/req0005*.md
# Developer must manually track which CIPs implement this
```

**Problem**: Relationships between components are invisible without manual inspection.

### Bad: Complex Resumption

```bash
# ❌ Multi-step process to figure out status
git status
git log -5
grep -r "status:" cip/*.md
grep -r "status:" backlog/**/*.md
# ... manual analysis to determine what's next
```

**Problem**: Requires sustained focus and multiple commands to understand state.

### Bad: No Prioritization

```bash
# ❌ Overwhelming list without context
ls backlog/**/*.md

62 files found
```

**Problem**: No indication of what's ready, what's in progress, or what's priority.

### Bad: Stale Context

```bash
# ❌ Manual STATUS.md that's never updated
cat STATUS.md

Last updated: 2025-12-01
Current work:
  - CIP-0008 (but actually closed 3 weeks ago)
  - REQ-0003 (but new requirements added since then)
```

**Problem**: Manual tracking gets stale. Automated status stays current.

## Conflicts

### Effortless Context Restoration vs. User Autonomy

**Tension**: Reducing cognitive load might tempt us to "just do it for the user" and automate decisions.

**Resolution**: **Strict separation between information and action**:
- Status commands are *read-only* (`./whats-next` shows state, suggests actions)
- Action commands are *explicit* (developer types the actual commands)
- Never conflate "knowing what to do" with "doing it automatically"

Example:
```bash
# ❌ Bad: Auto-acts
./fix-everything     # Too magical, removes control

# ✅ Good: Informs, user acts
./whats-next         # Shows what needs doing
# Developer explicitly runs actions based on recommendations
```

### Effortless Context Restoration vs. Simplicity at All Levels

**Tension**: Status tracking adds complexity (scripts, YAML parsing, cross-references).

**Resolution**: Accept that **context restoration is core functionality**, not optional feature. The `whats-next` script is worth the maintenance burden because developers will create ad-hoc status scripts if we don't provide a reliable one, leading to inconsistent, unreliable approaches.

**Design principle**: Keep status script fast (<2 seconds) and maintain it as first-class VibeSafe component.

### Effortless Context Restoration vs. Detail/Precision

**Tension**: Summary views might hide important details that developers need.

**Resolution**: Provide **progressive disclosure**:
- Default: High-level summary (current status, next actions)
- `--detailed`: Full breakdown with all relationships
- Component-specific flags: `--cip-only`, `--requirements-only`, `--backlog-only`

## Related Requirements

This tenet directly informs several VibeSafe requirements:

- **REQ-0005**: Clear Understanding of Project Status (primary requirement)
  - Defines WHAT we need (quick status understanding)
  - This tenet explains WHY it matters (context switching, cognitive load)
  
- **REQ-0001**: Standardized Component Metadata
  - Enables automated status tracking through machine-readable frontmatter
  - Without this, context restoration would require manual file inspection

- **REQ-0002**: Simple and Accessible Requirements Framework
  - Reduces cognitive load in requirements management
  - Supports effortless context restoration through simplicity

- **REQ-000B**: AI Access to Project Tenets
  - AI assistants also benefit from effortless context restoration
  - Tenets as information landmarks help AI understand project quickly

## Implementation Notes

The `./whats-next` script is the primary implementation of this tenet. It:
- Parses YAML frontmatter to extract status
- Calculates relationships between components
- Provides prioritized recommendations
- Runs fast enough for frequent use
- Supports progressive disclosure with flags

Future improvements should maintain this tenet's principles:
- Always read-only (never mutates project state)
- Fast execution (<2 seconds ideal)
- Clear, actionable output
- Progressive disclosure for detail when needed

## Benefits

1. **Lower Cognitive Load**: Developers don't need to remember state across sessions
2. **Faster Resumption**: Minutes to context-restore, not hours of reading files
3. **Better Project Velocity**: Developers more likely to make progress if resumption is easy
4. **Reduced Anxiety**: Clear visibility reduces stress about "what am I forgetting?"
5. **Multi-tasking Friendly**: Developers can context-switch without losing place
6. **Work-Life Balance**: Development fits around life, not vice versa
7. **Better AI Collaboration**: AI assistants can quickly understand project state

## Real-World Scenarios This Enables

**Scenario 1: Context Switching Developer**
- Works on VibeSafe project Monday
- Switches to client work Tuesday-Thursday
- Returns Friday morning
- Runs `./whats-next` → immediately knows where to continue
- No time wasted reconstructing state

**Scenario 2: New AI Assistant Session**
- Developer starts new Cursor session
- AI assistant runs `./whats-next` to understand project
- AI sees: CIP-0012 in progress, 3 files need frontmatter
- AI can immediately provide relevant assistance

**Scenario 3: Multi-Project Juggling**
- Developer maintains 5 VibeSafe-based projects
- Can't remember status of each
- Runs `./whats-next` in each → instant status overview
- Decides which project needs attention most urgently

**Scenario 4: Team Collaboration**
- New team member joins project
- Runs `./whats-next` to understand current work
- Clear picture of active CIPs, requirements, and backlog
- Can contribute productively without extensive onboarding

## Measuring Success

How do we know if this tenet is working?

- **Time to Resumption**: Developer can understand current state in <30 seconds
- **Mental Model Match**: Developer's understanding of state matches actual state
- **Action Clarity**: Developer knows exactly what to do next without analysis
- **Tool Usage**: `./whats-next` is run frequently (indicating it's valuable)
- **AI Effectiveness**: AI assistants provide relevant suggestions after running status check
- **Developer Confidence**: Developers report feeling "in control" of project state

## Version

1.0 (2026-01-09)




---
id: "human-authorship"
title: "Human Authorship and Accountability"
status: "Active"
created: "2026-01-10"
last_reviewed: "2026-01-10"
review_frequency: "Annual"
conflicts_with: ["simplicity-of-use"]
tags:
  - ai-human-interaction
  - governance
  - accountability
---

## Tenet: human-authorship

**Title**: Human Authorship and Accountability

**Description**: In VibeSafe, humans are the authors of decisions and bear ultimate accountability for outcomes. AI assistants can propose, draft, and automate, but their outputs are never authoritative by default. VibeSafe’s workflows exist to create explicit moments where a human reviews, decides, and takes responsibility for what enters the system. When responsibility is declared in metadata, it must be **single-threaded**: one primary accountable human per artifact.

**Quote**: *"AIs advise; humans decide."*

**Examples**:
- An AI assistant drafts a CIP, but a human reviews it and marks it **Accepted** before implementation begins
- Natural breakpoints where the assistant pauses for explicit human go/no-go at high-leverage decision points
- CIPs and commit messages record the human intent and rationale even when code/text was AI-generated
- Backlog tasks always name a human owner responsible for driving the task to completion or explicitly closing it
- Validation errors are treated as prompts for human judgment, not “paperwork” to be bypassed

**Counter-examples**:
- Merging AI-generated changes without a human understanding the intent, risks, and blast radius
- Treating “the AI said so” as sufficient rationale for a design decision
- Allowing “team”, “AI”, or empty placeholders to stand in for responsibility-bearing ownership
- Skipping checkpoints to move faster, thereby accumulating unowned risk

**Conflicts**:
- Can conflict with **simplicity-of-use** by adding friction
- Resolution: Keep human decision points minimal, predictable, and high-leverage; automate everything else

**Version**: 1.0 (2026-01-10)




---
id: "information-exploration-patterns"
title: "Information Exploration Patterns"
status: "Active"
created: "2025-05-05"
last_reviewed: "2026-01-03"
review_frequency: "Annual"
conflicts_with: []
tags:
  - information-architecture
  - navigation
  - user-experience
---

## Tenet: information-exploration-patterns

**Title**: Information Exploration Patterns

**Description**: VibeSafe supports different patterns of information exploration, from detailed focus on specific improvements to broader conceptual navigation. This approach parallels how humans naturally navigate information spaces, allowing both fine-grained understanding and big-picture perspective.

**Quote**: *"Navigate from detail to context and back again."*

**Examples**:
- Backlog items that focus on specific improvements while linking to broader goals
- CIPs that provide both detailed implementation plans and high-level motivation
- Documentation that offers both quick-start guides and comprehensive references
- Tenets that help connect specific decisions to general principles

**Counter-examples**:
- Documentation that only provides low-level details without context
- Isolated improvements with no connection to broader goals
- Rigid structures that don't support different exploration approaches
- Requiring linear reading without supporting different information needs

**Conflicts**:
- Can conflict with simplicity when supporting multiple exploration patterns adds complexity
- Resolution: Design core paths for common exploration patterns while enabling less common patterns without cluttering the primary experience

**Version**: 1.0 (2025-05-05) 

---
id: "shared-information-landmarks"
title: "Shared Information Landmarks"
status: "Active"
created: "2025-05-05"
last_reviewed: "2026-01-03"
review_frequency: "Annual"
conflicts_with: []
tags:
  - information-architecture
  - collaboration
  - ai-human-interaction
---

## Tenet: shared-information-landmarks

**Title**: Shared Information Landmarks

**Description**: VibeSafe creates explicit "information landmarks" in code and documentation that serve as fixed reference points for both humans and AI systems. These landmarks provide a shared conceptual framework that grounds understanding and enables reliable exploration of complex information spaces.

**Quote**: *"Reliable collaboration requires shared reference points."*

**Examples**:
- CIPs that explicitly outline reasoning behind changes
- Tenets that define clear guiding principles
- Directory structures that organize information in intuitive ways
- Self-documenting code with clear naming conventions

**Counter-examples**:
- Implicit design decisions with no documented rationale
- Code organization that requires insider knowledge to navigate
- Inconsistent terminology across different parts of a system
- Documentation that doesn't reflect the actual structure

**Conflicts**:
- May conflict with rapid iteration when maintaining landmarks requires additional effort
- Resolution: Design landmark patterns that minimize maintenance overhead

**Version**: 1.0 (2025-05-05) 

---
id: "simplicity-of-use"
title: "Simplicity at All Levels"
status: "Active"
created: "2025-05-05"
last_reviewed: "2026-01-03"
review_frequency: "Annual"
conflicts_with: ["user-autonomy"]
tags:
  - design
  - philosophy
  - simplicity
  - dependencies
---

## Tenet: simplicity-of-use

**Title**: Simplicity at All Levels

**Description**: We prioritize ease of adoption and daily use over theoretical elegance or technical prowess. VibeSafe should be lightweight in implementation, with minimal dependencies that are commonly available. We favor simplicity both in user experience and in implementation.

**Quote**: *"Simplicity matters everywhere - in usage, code, and dependencies."*

**Examples**:
- One-line installation scripts that handle different environments automatically
- Templates that provide clear starting points for new users
- Consistent naming and behavior patterns across different features
- Minimal dependencies that are standard across platforms
- Core functionality with well-defined extension points for others to build upon
- Clean, maintainable codebase that avoids unnecessary complexity

**Counter-examples**:
- Requiring users to understand internal implementation details
- Exposing configuration options for everything without good defaults
- Prioritizing implementation elegance over usability
- Adding dependencies that are rarely available or difficult to install
- Feature bloat that makes the system harder to maintain and understand
- Overly complex implementation that's difficult to maintain or extend

**Conflicts**:
- Can conflict with "User Autonomy" when simplification limits flexibility
- Resolution: Layer complexity - simple for basic use, configurable for advanced use

**Version**: 1.2 (2025-05-05) 

---
id: "user-autonomy"
title: "User Autonomy Over Prescription"
status: "Active"
created: "2025-05-05"
last_reviewed: "2026-01-03"
review_frequency: "Annual"
conflicts_with: ["simplicity-of-use"]
tags:
  - design
  - philosophy
  - user-experience
---

## Tenet: user-autonomy

**Title**: User Autonomy Over Prescription

**Description**: We provide tools and frameworks that respect users' freedom to make their own architectural and implementation choices. We avoid making decisions that restrict users unnecessarily. When designing solutions, we build flexibility in from the start rather than imposing our preferred approach.

**Quote**: *"We optimize for configurability over our own preferences."*

**Examples**:
- The gist integration system (CIP-0003) provides multiple implementation options and a flexible architecture
- The installation system offers both minimal shell scripts and more feature-rich Python implementations
- Configuration files allow customization of default behaviors

**Counter-examples**:
- Forcing users to adopt a rigid directory structure with no configuration options
- Hardcoding assumptions about development environments
- Requiring specific tools or platforms without alternatives

**Conflicts**:
- Can conflict with "Simplicity at the Point of Use" when too many options create complexity
- Resolution: Provide sensible defaults while allowing configuration

**Version**: 1.0 (2025-05-05) 

---
id: "validation-led-development"
title: "Build Verification Before Implementation"
status: "Active"
created: "2026-01-03"
last_reviewed: "2026-01-03"
review_frequency: "Annual"
conflicts_with: []
tags:
  - testing
  - quality
  - development-practice
  - dogfooding
---

## Tenet: validation-led-development

**Title**: Build Verification Before Implementation

**Description**: For significant changes, build validation and testing infrastructure before implementing the feature itself. This ensures we can verify conformance to specifications as we build, catch errors early, and provide confidence that the implementation matches the design. This doesn't mean exhaustive testing for trivial changes, but for substantial work (like CIP-0011), build the "gold standard" checker first.

**Quote**: *"Validate the spec, then build to the spec."*

**Examples**:
- Creating `validate_vibesafe_structure.py` (Phase 0a) before implementing YAML changes (Phase 0)
- Writing test cases based on CIP acceptance criteria before implementation begins
- Building schema validators before migrating data formats
- Creating property-based tests that encode specifications
- The validation script itself serves as executable specification
- Test suite that validates backlog/CIP YAML frontmatter structure

**Counter-examples**:
- Building entire feature first, then trying to retrofit tests
- No way to verify conformance except manual inspection
- "Testing is optional" mindset
- Over-testing trivial changes (adding a comment doesn't need validation infrastructure)
- Validation so complex it's harder to maintain than the feature
- Creating validators that test implementation details instead of specifications

**Practices**:
- For CIPs: Create validation script if changing system structure
- For features: Write tests encoding acceptance criteria first
- For migrations: Build validators for old and new formats
- Skip for: Documentation fixes, simple bug fixes, trivial changes
- Validators should be simple, fast, and focused on specifications

**Conflicts**:
- Can conflict with "Simplicity at All Levels" when validation infrastructure becomes complex
- Resolution: Apply validation-led approach to significant changes only. Trivial changes don't need validation infrastructure. Keep validators simple and focused on specs, not implementation details.

**Synergies**:
- **Documentation-as-Code**: Validation scripts are executable documentation of specifications
- **Information Landmarks**: Validators serve as fixed reference points defining "correct" structure
- **Dogfooding**: Phase 0a demonstrates this tenet - we validate VibeSafe follows its own specs

**Version**: 1.0 (2026-01-03)

