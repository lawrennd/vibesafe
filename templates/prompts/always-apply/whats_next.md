# VibeSafe Project Status Summarizer ("What's Next" Script)

## What is the "What's Next" Script?

The "What's Next" script is a project status summarizer that helps LLMs and human users quickly understand the current state of the VibeSafe project and identify pending tasks.

## When to Use the "What's Next" Script

Use the "What's Next" script when:

- You are beginning work on the VibeSafe project and need context
- You want to understand the current project priorities
- You need to identify which files need YAML frontmatter
- You are looking for high-priority tasks to work on
- You need to see the Git status, CIPs, and backlog in one view

## How to Run the Script

After installation (using `./install-whats-next.sh`), run the script from the root directory of the VibeSafe repository:

```bash
./whats-next
```

If you prefer to run it directly, make sure to activate the VibeSafe virtual environment first:

```bash
source .venv-vibesafe/bin/activate
python scripts/whats_next.py
deactivate  # When finished
```

**Note**: VibeSafe uses `.venv-vibesafe` for its own dependencies (PyYAML) to avoid conflicts with user project virtual environments that typically use `.venv`.

### Command Line Options

The script supports several command line options:

- `--no-git`: Skip Git status information
- `--no-color`: Disable colored output
- `--cip-only`: Only show CIP information
- `--backlog-only`: Only show backlog information
- `--requirements-only`: Only show requirement coverage
- `--tenets-only`: Only show tenet health
- `--quiet`: Suppress all output except next steps
- `--no-github`: Skip GitHub enrichment (no `gh` calls)

Examples:

```bash
# Show only the next steps (useful for quick reference)
./whats-next --quiet

# Focus only on CIPs
./whats-next --cip-only
```

## What the Script Provides

The script provides a comprehensive overview of:

1. **Git Status**: Current branch, recent commits, modified files, untracked files
2. **CIP Status**: All CIPs categorized by status (proposed, accepted, implemented, closed)
3. **CoE Status**: Open/Analysed/Closed Correction of Error documents (CIP-0016), when `coe/` exists
4. **Backlog Status**: Backlog items with priority and status information
5. **Tenet Health**: Tenets by status, overdue reviews, declared conflicts, tenets no requirement cites
6. **Requirement Coverage**: Requirements by status, the oldest unaddressed one, Ready requirements with no CIP
7. **Recommended Next Steps**: Prioritized actions based on the project's current state
8. **Files Needing YAML Frontmatter**: Specific files missing required metadata

## For LLMs: How to Use This Information

As an LLM working on the VibeSafe project, you should:

1. Run the "What's Next" script at the beginning of your session
2. Review the recommended next steps section for guidance on priorities
3. Pay attention to any files needing YAML frontmatter
4. Focus on high-priority backlog items, accepted CIPs, and open/analysed CoEs
5. Check the current branch before making changes

This approach ensures you have the necessary context to make informed decisions about what to work on and how to prioritize tasks.

## Installation

The "What's Next" script requires Python 3.6+ and the PyYAML library. It uses a virtual environment to manage dependencies.

To install:

```bash
# This creates a virtual environment and sets up a convenient wrapper
./install-whats-next.sh
```

## YAML Frontmatter

The script checks for YAML frontmatter in CIPs and backlog items. All such files should have proper frontmatter with required metadata fields.

GitHub links belong in frontmatter too: `github_issues`, `github_prs` and `github_discussions` (lists of numbers; legacy `github_issue: 42` is accepted). When `gh` is installed and authenticated against a GitHub remote, `whats-next` shows each linked item's title and state and suggests follow-ups; otherwise it skips GitHub silently. It never changes VibeSafe status from GitHub state (CIP-001A). For examples, see the [YAML Frontmatter Examples](mdc:../docs/yaml_frontmatter_examples.md) document.

## Documentation

For detailed documentation on the "What's Next" script, see [docs/whats_next_script.md](mdc:../docs/whats_next_script.md).
