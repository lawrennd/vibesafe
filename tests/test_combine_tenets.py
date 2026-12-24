"""
Tests for tenet parsing and rule generation in combine_tenets.py (CIP-0011 Phase 3).
"""

import os
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from test_support import load_module_from_path

ct = load_module_from_path(
    "tenets.combine_tenets",
    Path(__file__).resolve().parents[1] / "templates" / "tenets" / "combine_tenets.py",
)

BOLD_FIELD_TENET = """---
id: "simplicity-of-use"
title: "Simplicity at All Levels"
status: "Active"
---

## Tenet: simplicity-of-use

**Title**: Simplicity at All Levels

**Description**: We prioritize ease of use.

**Quote**: *"Simplicity matters everywhere."*

**Examples**:
- One-line install

**Counter-examples**:
- Rare dependencies

**Conflicts**:
- Can conflict with autonomy
"""

HEADING_TENET = """---
id: "effortless-context-restoration"
title: "Effortless Context Restoration"
status: "Active"
---

# Project Tenet: Effortless Context Restoration

## Description

Work is intermittent.

Developers return after weeks away.

## Quote

*"The system remembers, so you don't have to."*

## Examples

- Single command status check

## Counter-examples

- Manual tracking

## Conflicts

- Tension with autonomy
"""


class TestParseTenet(unittest.TestCase):
    def test_bold_field_tenet(self):
        meta = ct.parse_tenet(BOLD_FIELD_TENET)
        self.assertEqual(meta["title"], "Simplicity at All Levels")
        self.assertEqual(meta["description"], "We prioritize ease of use.")
        self.assertEqual(meta["quote"], "Simplicity matters everywhere.")
        self.assertIn("One-line install", meta["examples"])
        self.assertIn("Rare dependencies", meta["counter_examples"])
        self.assertIn("autonomy", meta["conflicts"])
        self.assertEqual(meta["status"], "Active")

    def test_heading_tenet_uses_frontmatter_title_and_sections(self):
        meta = ct.parse_tenet(HEADING_TENET)
        self.assertEqual(meta["title"], "Effortless Context Restoration")
        self.assertIn("Work is intermittent.", meta["description"])
        self.assertIn("Developers return after weeks away.", meta["description"])
        self.assertEqual(meta["quote"], "The system remembers, so you don't have to.")
        self.assertIn("Single command status check", meta["examples"])
        self.assertIn("Manual tracking", meta["counter_examples"])
        self.assertIn("Tension with autonomy", meta["conflicts"])

    def test_title_falls_back_to_heading_without_frontmatter(self):
        meta = ct.parse_tenet("# Project Tenet: Plain Words\n\n## Description\nText.\n")
        self.assertEqual(meta["title"], "Plain Words")
        self.assertEqual(meta["status"], "Active")

    def test_frontmatter_title_wins_over_body(self):
        content = '---\ntitle: "Front"\n---\n\n**Title**: Body\n'
        self.assertEqual(ct.parse_tenet(content)["title"], "Front")

    def test_status_is_read_from_frontmatter(self):
        self.assertEqual(ct.parse_tenet('---\nstatus: "Archived"\n---\n')["status"], "Archived")

    def test_frontmatter_parses_without_pyyaml(self):
        original = ct.YAML_AVAILABLE
        ct.YAML_AVAILABLE = False
        try:
            meta = ct.parse_tenet('---\ntitle: "No Yaml"\nstatus: Under Review\n---\n')
        finally:
            ct.YAML_AVAILABLE = original
        self.assertEqual(meta["title"], "No Yaml")
        self.assertEqual(meta["status"], "Under Review")

    def test_unclosed_frontmatter_is_treated_as_body(self):
        meta = ct.parse_tenet("---\ntitle: x\n\n**Title**: Body Title\n")
        self.assertEqual(meta["title"], "Body Title")

    def test_invalid_frontmatter_falls_back_to_body(self):
        meta = ct.parse_tenet("---\ntitle: [unclosed\n---\n\n# Project Tenet: Heading Title\n")
        self.assertEqual(meta["title"], "Heading Title")

    def test_file_and_content_entry_points_agree(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.md"
            path.write_text(BOLD_FIELD_TENET, encoding="utf-8")
            self.assertEqual(ct.extract_tenet_metadata(str(path)), ct.extract_tenet_metadata_for_cursor_rules(BOLD_FIELD_TENET))


class TestRuleGeneration(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.tenets = self.tmp / "tenets"
        (self.tenets / "proj").mkdir(parents=True)
        self.rules = self.tmp / "rules"

    def _write(self, name, content):
        (self.tenets / "proj" / name).write_text(content, encoding="utf-8")

    def _rule(self, tenet_id):
        return self.rules / f"project_tenet_{tenet_id}.mdc"

    def test_heading_tenet_rule_has_real_title_and_content(self):
        self._write("effortless-context-restoration.md", HEADING_TENET)
        ct.generate_cursor_rules_from_tenets(self.tenets, self.rules)
        text = self._rule("effortless-context-restoration").read_text()
        self.assertIn("# Project Tenet: Effortless Context Restoration", text)
        self.assertNotIn("Unknown", text)
        self.assertIn("Work is intermittent.", text)

    def test_stale_generated_rule_is_refreshed(self):
        self._write("effortless-context-restoration.md", HEADING_TENET)
        self.rules.mkdir()
        self._rule("effortless-context-restoration").write_text("# Project Tenet: Unknown\n")
        ct.generate_cursor_rules_from_tenets(self.tenets, self.rules)
        self.assertIn("Effortless Context Restoration", self._rule("effortless-context-restoration").read_text())

    def test_unchanged_rule_is_not_rewritten(self):
        self._write("simplicity-of-use.md", BOLD_FIELD_TENET)
        ct.generate_cursor_rules_from_tenets(self.tenets, self.rules)
        rule = self._rule("simplicity-of-use")
        os.utime(rule, (1, 1))
        ct.generate_cursor_rules_from_tenets(self.tenets, self.rules)
        self.assertEqual(rule.stat().st_mtime, 1)

    def test_archived_tenet_gets_no_rule_and_its_old_rule_is_removed(self):
        self._write("old-idea.md", '---\ntitle: "Old Idea"\nstatus: "Archived"\n---\n\n## Description\nGone.\n')
        self.rules.mkdir()
        self._rule("old-idea").write_text("stale")
        ct.generate_cursor_rules_from_tenets(self.tenets, self.rules)
        self.assertFalse(self._rule("old-idea").exists())

    def test_under_review_tenet_still_gets_a_rule(self):
        self._write("in-doubt.md", '---\ntitle: "In Doubt"\nstatus: "Under Review"\n---\n\n## Description\nMaybe.\n')
        ct.generate_cursor_rules_from_tenets(self.tenets, self.rules)
        self.assertTrue(self._rule("in-doubt").exists())

    def test_non_tenet_files_are_skipped(self):
        self._write("README.md", "# Readme\n")
        (self.tenets / "tenet_template.md").write_text("# Template\n")
        ct.generate_cursor_rules_from_tenets(self.tenets, self.rules)
        self.assertEqual(list(self.rules.glob("*.mdc")), [])


class TestCombine(unittest.TestCase):
    def test_combined_output_skips_archived_and_reads_frontmatter_ids(self):
        tmp = Path(tempfile.mkdtemp())
        (tmp / "a.md").write_text(HEADING_TENET, encoding="utf-8")
        (tmp / "b.md").write_text('---\nid: "b"\ntitle: "B"\nstatus: "Archived"\n---\n\nArchived body\n', encoding="utf-8")
        (tmp / "README.md").write_text("# About these tenets\n", encoding="utf-8")
        out_md, out_yaml = tmp / "out.md", tmp / "out.yaml"
        ct.combine_tenets(str(tmp), str(out_md), str(out_yaml))
        text = out_md.read_text()
        self.assertIn("Work is intermittent.", text)
        self.assertNotIn("Archived body", text)
        self.assertNotIn("About these tenets", text)
        if ct.YAML_AVAILABLE:
            import yaml
            data = yaml.safe_load(out_yaml.read_text())
            self.assertEqual([t["id"] for t in data["tenets"]], ["effortless-context-restoration"])
            self.assertEqual(data["tenets"][0]["title"], "Effortless Context Restoration")


if __name__ == "__main__":
    unittest.main()
