"""Authoring templates and agent prompts expose the optional GitHub link fields (CIP-001A)."""

from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]

GITHUB_FIELDS = ("github_issues", "github_prs", "github_discussions")

TEMPLATES = [
    ("templates/cip/cip_template.md", "cip/cip_template.md"),
    ("templates/backlog/task_template.md", "backlog/task_template.md"),
    ("templates/coe/coe_template.md", "coe/coe_template.md"),
]

PROMPTS = [
    "templates/prompts/context-specific/cip.md",
    "templates/prompts/context-specific/backlog.md",
    "templates/prompts/context-specific/coe.md",
    "templates/prompts/always-apply/whats_next.md",
]


def _frontmatter(text: str) -> str:
    assert text.startswith("---\n")
    return text.split("---\n", 2)[1]


@pytest.mark.parametrize("canonical,_installed", TEMPLATES)
def test_template_frontmatter_declares_github_fields(canonical, _installed):
    frontmatter = _frontmatter((REPO / canonical).read_text(encoding="utf-8"))
    for field in GITHUB_FIELDS:
        assert f"{field}:" in frontmatter, f"{canonical} is missing {field}"


@pytest.mark.parametrize("canonical,installed", TEMPLATES)
def test_installed_template_matches_canonical(canonical, installed):
    assert (REPO / installed).read_text(encoding="utf-8") == (REPO / canonical).read_text(encoding="utf-8")


@pytest.mark.parametrize("prompt", PROMPTS)
def test_prompt_says_github_ids_go_in_frontmatter(prompt):
    text = (REPO / prompt).read_text(encoding="utf-8")
    assert "github_issues" in text and "frontmatter" in text, prompt
