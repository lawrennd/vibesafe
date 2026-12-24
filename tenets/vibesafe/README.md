# VibeSafe Tenets

**These are VibeSafe's own tenets**: the guiding principles for how VibeSafe itself is built.

## Where They Apply

In this repository, VibeSafe's tenets are the project's tenets. `tenets/combine_tenets.py` turns each one into an always-applied agent rule, `.cursor/rules/project_tenet_<id>.mdc`, exactly as it does for any project's tenets.

They are **not** installed into user projects. A user project writes its own tenets in its own `tenets/` directory, and those become that project's `project_tenet_*.mdc` rules. VibeSafe's tenets serve user projects as worked examples of the format, which is why they live here rather than in `templates/`. The framework guidance users do receive (the WHY→WHAT→HOW→DO hierarchy, bottom-up linking, naming conventions) comes from the generated component prompts, not from these tenets.

## VibeSafe's Tenets

1. **validation-led-development**: Build verification before implementation (for significant changes)
2. **simplicity-of-use**: Prioritize ease of adoption and daily use
3. **documentation-as-code**: Documentation and implementation as a unified whole
4. **user-autonomy**: Respect users' freedom to make their own choices
5. **shared-information-landmarks**: Create explicit reference points for collaboration
6. **information-exploration-patterns**: Support different patterns of information exploration
7. **human-authorship**: AIs advise; humans decide (humans author decisions and own outcomes)
8. **effortless-context-restoration**: The system remembers project state, so you don't have to, but you stay in control

## Maintenance

Each tenet records `status`, `last_reviewed`, `review_frequency` and `conflicts_with` in its YAML frontmatter. Reviews follow the process in [`tenets/README.md`](../README.md#reviewing-tenets). The structure validator warns when a review is overdue or a declared conflict is not reciprocated.

When adding or changing a tenet:
1. Edit the file in `tenets/vibesafe/`
2. Re-run the installer, or `python tenets/combine_tenets.py --generate-prompts --tenets-dir tenets --output-dir .cursor/rules`, to refresh the generated rules
3. Commit the tenet file; the generated `project_tenet_*.mdc` rules are gitignored
