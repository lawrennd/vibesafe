"""
Tests for tenet review and conflict checks in validate_vibesafe_structure.py (CIP-0011 Phase 3).
"""

import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from test_support import load_module_from_path

v = sys.modules.get("scripts.validate_vibesafe_structure") or load_module_from_path(
    "scripts.validate_vibesafe_structure",
    Path(__file__).resolve().parents[1] / "templates" / "scripts" / "validate_vibesafe_structure.py",
)


def tenet(tenet_id, status="Active", last_reviewed="2026-01-03", frequency="Annual", conflicts=None):
    lines = [
        f'id: "{tenet_id}"', f'title: "{tenet_id}"', f'status: "{status}"', 'created: "2025-01-01"',
        f'last_reviewed: "{last_reviewed}"', f'review_frequency: "{frequency}"',
    ]
    if conflicts is not None:
        lines.append(f"conflicts_with: {conflicts!r}".replace("'", '"'))
    return "---\n" + "\n".join(lines) + "\n---\n\n# Tenet\n"


class TenetFixture(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.root, "tenets", "proj"))
        self.result = v.ValidationResult()

    def write(self, tenet_id, content):
        with open(os.path.join(self.root, "tenets", "proj", f"{tenet_id}.md"), "w", encoding="utf-8") as f:
            f.write(content)

    def warnings(self):
        return [str(w) for w in self.result.warnings]


class TestReviewDue(unittest.TestCase):
    def test_due_date_from_frequency(self):
        self.assertEqual(v.tenet_review_due({"last_reviewed": "2026-01-03", "review_frequency": "Annual"}), date(2027, 1, 3))
        self.assertEqual(v.tenet_review_due({"last_reviewed": date(2026, 1, 1), "review_frequency": "quarterly"}), date(2026, 4, 2))
        self.assertEqual(v.tenet_review_due({"last_reviewed": "2026-01-01", "review_frequency": "Monthly"}), date(2026, 1, 31))
        self.assertEqual(v.tenet_review_due({"last_reviewed": "2026-01-01", "review_frequency": "Semi-annual"}), date(2026, 7, 2))

    def test_no_due_date_when_fields_missing_or_unreadable(self):
        self.assertIsNone(v.tenet_review_due({}))
        self.assertIsNone(v.tenet_review_due({"last_reviewed": "soon", "review_frequency": "Annual"}))
        self.assertIsNone(v.tenet_review_due({"last_reviewed": "2026-01-01", "review_frequency": "Whenever"}))


class TestReviewChecks(TenetFixture):
    def test_overdue_active_tenet_warns(self):
        self.write("old", tenet("old", last_reviewed="2025-01-01"))
        v.check_tenet_reviews(self.root, self.result, today=date(2026, 12, 24))
        self.assertEqual(len(self.result.warnings), 1)
        self.assertIn("review overdue", self.warnings()[0])
        self.assertIn("2026-01-01", self.warnings()[0])

    def test_current_tenet_is_quiet(self):
        self.write("fresh", tenet("fresh", last_reviewed="2026-06-01"))
        v.check_tenet_reviews(self.root, self.result, today=date(2026, 12, 24))
        self.assertEqual(self.result.warnings, [])

    def test_archived_tenet_is_never_overdue(self):
        self.write("gone", tenet("gone", status="Archived", last_reviewed="2020-01-01"))
        v.check_tenet_reviews(self.root, self.result, today=date(2026, 12, 24))
        self.assertEqual(self.result.warnings, [])

    def test_unknown_frequency_warns(self):
        self.write("vague", tenet("vague", frequency="Whenever"))
        v.check_tenet_reviews(self.root, self.result, today=date(2026, 12, 24))
        self.assertIn("review_frequency 'Whenever'", self.warnings()[0])

    def test_defaults_to_today(self):
        self.write("ancient", tenet("ancient", last_reviewed="2000-01-01"))
        v.check_tenet_reviews(self.root, self.result)
        self.assertEqual(len(self.result.warnings), 1)


class TestConflictChecks(TenetFixture):
    def test_reciprocal_pair_is_quiet(self):
        self.write("a", tenet("a", conflicts=["b"]))
        self.write("b", tenet("b", conflicts=["a"]))
        v.check_tenet_conflicts(self.root, self.result)
        self.assertEqual(self.result.warnings, [])

    def test_one_sided_pair_warns_once(self):
        self.write("a", tenet("a", conflicts=["b"]))
        self.write("b", tenet("b"))
        v.check_tenet_conflicts(self.root, self.result)
        self.assertEqual(len(self.result.warnings), 1)
        self.assertIn("'b' does not list 'a'", self.warnings()[0])

    def test_missing_target_warns(self):
        self.write("a", tenet("a", conflicts=["nope"]))
        v.check_tenet_conflicts(self.root, self.result)
        self.assertIn("'nope' which doesn't exist", self.warnings()[0])

    def test_single_string_value_is_accepted(self):
        self.write("a", '---\nid: "a"\ntitle: "a"\nstatus: "Active"\nconflicts_with: "b"\n---\n')
        self.write("b", tenet("b", conflicts=["a"]))
        v.check_tenet_conflicts(self.root, self.result)
        self.assertEqual(self.result.warnings, [])

    def test_conflict_pairs_lists_each_pair_once(self):
        self.write("a", tenet("a", conflicts=["b", "c"]))
        self.write("b", tenet("b", conflicts=["a"]))
        self.write("c", tenet("c"))
        self.assertEqual(v.tenet_conflict_pairs(self.root), [("a", "b"), ("a", "c")])

    def test_archived_tenets_are_left_out_of_conflict_checks(self):
        self.write("a", tenet("a", conflicts=["b"]))
        self.write("b", tenet("b", status="Archived"))
        v.check_tenet_conflicts(self.root, self.result)
        self.assertIn("archived", self.warnings()[0].lower())
        self.assertEqual(v.tenet_conflict_pairs(self.root), [])


class TestMainRunsTenetChecks(TenetFixture):
    def test_main_reports_overdue_tenet(self):
        self.write("ancient", tenet("ancient", last_reviewed="2000-01-01"))
        argv = ["validate", "--root", self.root, "--no-governance-drift", "--no-cip-backlog-check"]
        from unittest import mock
        import io
        from contextlib import redirect_stdout
        out = io.StringIO()
        with mock.patch.object(sys, "argv", argv), redirect_stdout(out):
            try:
                v.main()
            except SystemExit:
                pass
        self.assertIn("review overdue", out.getvalue())


if __name__ == "__main__":
    unittest.main()
