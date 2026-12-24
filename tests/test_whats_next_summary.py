"""
Tests for the tenet health and requirement coverage views in whats_next.py (CIP-0011 Phase 4).
"""

import io
import os
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from test_support import load_module_from_path

SCRIPT = Path(__file__).resolve().parents[1] / "templates" / "scripts" / "whats_next.py"
wn = sys.modules.get("scripts.whats_next") or load_module_from_path("scripts.whats_next", SCRIPT)

TODAY = date(2026, 12, 24)


def _write(root: Path, rel: str, frontmatter: str, body: str = "") -> None:
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"---\n{frontmatter.strip()}\n---\n\n{body}\n", encoding="utf-8")


def make_project(root: Path) -> None:
    _write(root, "tenets/simple.md", """
id: "simple"
title: "Simplicity"
status: "Active"
last_reviewed: "2025-01-01"
review_frequency: "Annual"
conflicts_with: ["autonomy"]
""")
    _write(root, "tenets/autonomy.md", """
id: "autonomy"
title: "Autonomy"
status: "Active"
last_reviewed: "2026-12-01"
review_frequency: "Annual"
conflicts_with: ["simple"]
""")
    _write(root, "tenets/doubtful.md", """
id: "doubtful"
title: "Doubtful"
status: "Under Review"
last_reviewed: "2026-12-01"
review_frequency: "Quarterly"
""")
    _write(root, "tenets/retired.md", """
id: "retired"
title: "Retired"
status: "Archived"
last_reviewed: "2020-01-01"
review_frequency: "Annual"
""")
    (root / "tenets" / "README.md").write_text("# Tenets\n", encoding="utf-8")
    _write(root, "requirements/req0001_install.md", """
id: "0001"
title: "One-line install"
status: "Ready"
created: "2026-01-01"
related_tenets: ["simple"]
""")
    _write(root, "requirements/req0002_covered.md", """
id: "0002"
title: "Covered requirement"
status: "Ready"
created: "2026-12-01"
related_tenets: ["simple", "autonomy"]
""")
    _write(root, "requirements/req0003_old.md", """
id: "0003"
title: "Old idea"
status: "Proposed"
created: "2026-02-01"
""")
    _write(root, "requirements/req0004_done.md", """
id: "0004"
title: "Done"
status: "Validated"
created: "2025-01-01"
""")
    _write(root, "cip/cip0001.md", """
id: "0001"
title: "Covering CIP"
status: "Accepted"
related_requirements: ["REQ-0002"]
""")


class ProjectTestCase(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        make_project(self.root)

    def tearDown(self):
        self._tmp.cleanup()


class TestTenetHealth(ProjectTestCase):
    def setUp(self):
        super().setUp()
        self.health = wn.tenet_health(str(self.root), today=TODAY)

    def test_counts_by_status(self):
        self.assertEqual(self.health["total"], 4)
        self.assertEqual(self.health["by_status"], {"Active": 2, "Under Review": 1, "Archived": 1})

    def test_overdue_uses_the_validator_rule_and_ignores_archived(self):
        self.assertEqual([t["id"] for t in self.health["overdue"]], ["simple"])
        self.assertEqual(self.health["overdue"][0]["due"], "2026-01-01")

    def test_under_review_tenets_are_listed(self):
        self.assertEqual(self.health["under_review"], ["doubtful"])

    def test_declared_conflicts(self):
        self.assertEqual(self.health["conflicts"], [("autonomy", "simple")])

    def test_usage_counts_requirements_citing_each_tenet(self):
        self.assertEqual(self.health["usage"], {"autonomy": ["0002"], "doubtful": [], "simple": ["0001", "0002"]})
        self.assertEqual(self.health["unused"], ["doubtful"])

    def test_missing_tenets_directory_gives_none(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertIsNone(wn.tenet_health(empty, today=TODAY))


class TestRequirementCoverage(ProjectTestCase):
    def setUp(self):
        super().setUp()
        self.coverage = wn.requirement_coverage(str(self.root), today=TODAY)

    def test_counts_by_status(self):
        self.assertEqual(self.coverage["total"], 4)
        self.assertEqual(self.coverage["by_status"], {"Ready": 2, "Proposed": 1, "Validated": 1})

    def test_oldest_unaddressed_requirement(self):
        oldest = self.coverage["oldest_unaddressed"]
        self.assertEqual((oldest["id"], oldest["status"], oldest["age_days"]), ("0001", "Ready", 357))

    def test_ready_requirements_without_a_cip(self):
        self.assertEqual([r["id"] for r in self.coverage["ready_uncovered"]], ["0001"])

    def test_stale_requirements_are_unaddressed_and_old(self):
        self.assertEqual([r["id"] for r in self.coverage["stale"]], ["0001", "0003"])

    def test_requirement_a_cip_lists_is_not_unaddressed(self):
        _write(self.root, "requirements/req0002_covered.md",
               'id: "0002"\ntitle: "Covered requirement"\nstatus: "Ready"\ncreated: "2020-01-01"')
        coverage = wn.requirement_coverage(str(self.root), today=TODAY)
        self.assertEqual(coverage["oldest_unaddressed"]["id"], "0001")
        self.assertNotIn("0002", [r["id"] for r in coverage["stale"]])

    def test_requirement_ids_are_normalised(self):
        for value in ("0002", "REQ-0002", "req0002", 2, "2", "req0002_covered"):
            self.assertEqual(wn._requirement_id(value), "0002", value)
        self.assertEqual(wn._requirement_id("00ab"), "00AB")

    def test_missing_requirements_directory_gives_none(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertIsNone(wn.requirement_coverage(empty, today=TODAY))

    def test_requirement_without_created_date_has_no_age(self):
        _write(self.root, "requirements/req0005_undated.md", 'id: "0005"\ntitle: "Undated"\nstatus: "Proposed"')
        coverage = wn.requirement_coverage(str(self.root), today=TODAY)
        self.assertEqual(coverage["oldest_unaddressed"]["id"], "0001")
        self.assertNotIn("0005", [r["id"] for r in coverage["stale"]])


class TestSummarySteps(ProjectTestCase):
    def test_tenet_steps(self):
        steps = wn.tenet_health_steps(wn.tenet_health(str(self.root), today=TODAY))
        text = "\n".join(steps)
        self.assertIn("Review tenet 'simple'", text)
        self.assertIn("declared conflict with 'autonomy'", text)
        self.assertIn("Conclude the review of tenet 'doubtful'", text)
        self.assertNotIn("retired", text)

    def test_requirement_steps(self):
        steps = wn.requirement_coverage_steps(wn.requirement_coverage(str(self.root), today=TODAY))
        text = "\n".join(steps)
        self.assertIn("Write a CIP for Ready requirement REQ-0001", text)
        self.assertIn("REQ-0003 (Old idea) has been Proposed for 326 days", text)
        self.assertNotIn("REQ-0001 (One-line install) has been", text)
        self.assertNotIn("REQ-0002", text)

    def test_no_data_gives_no_steps(self):
        self.assertEqual(wn.tenet_health_steps(None), [])
        self.assertEqual(wn.requirement_coverage_steps(None), [])

    def test_steps_reach_generate_next_steps(self):
        health = wn.tenet_health(str(self.root), today=TODAY)
        coverage = wn.requirement_coverage(str(self.root), today=TODAY)
        with mock.patch.object(wn, "scan_coes", return_value=None):
            steps = wn.generate_next_steps({}, {}, {}, {"has_framework": False},
                                           tenet_health=health, requirement_coverage=coverage)
        text = "\n".join(steps)
        self.assertIn("Review tenet 'simple'", text)
        self.assertIn("Write a CIP for Ready requirement REQ-0001", text)

    def test_frontmatter_tenet_health_replaces_the_mtime_review_hint(self):
        health = wn.tenet_health(str(self.root), today=TODAY)
        with mock.patch.object(wn, "scan_coes", return_value=None):
            steps = wn.generate_next_steps({}, {}, {}, {"has_framework": False},
                                           tenet_info={"status": "exists", "needs_review": True},
                                           tenet_health=health)
        self.assertFalse(any("Review and update project tenets" in s for s in steps))


class TestSummaryInProcess(ProjectTestCase):
    def run_main(self, *flags):
        argv = ["whats_next.py", "--no-git", "--no-github", "--skip-validation", "--no-update", "--no-color", *flags]
        cwd = os.getcwd()
        os.chdir(self.root)
        try:
            with mock.patch.object(sys, "argv", argv), mock.patch("sys.stdout", new_callable=io.StringIO) as out:
                wn.main()
        finally:
            os.chdir(cwd)
        return out.getvalue()

    def test_print_tenet_health_lists_overdue_reviews(self):
        with mock.patch("sys.stdout", new_callable=io.StringIO) as out:
            wn.print_tenet_health(wn.tenet_health(str(self.root), today=TODAY))
        self.assertIn("Overdue for review:", out.getvalue())
        self.assertIn("simple (due 2026-01-01)", out.getvalue())

    def test_tenets_only_next_steps_are_tenet_steps(self):
        out = self.run_main("--tenets-only")
        self.assertIn("Review tenet 'simple'", out)
        self.assertNotIn("Requirements:", out)


class TestSummaryOutput(ProjectTestCase):
    def run_script(self, *flags):
        start = time.monotonic()
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--no-git", "--no-github", "--skip-validation",
             "--no-update", "--no-color", *flags],
            cwd=self.root, capture_output=True, text=True, timeout=30,
        )
        elapsed = time.monotonic() - start
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout, elapsed

    def test_local_only_run_is_under_two_seconds(self):
        out, elapsed = self.run_script()
        self.assertLess(elapsed, 2.0)
        self.assertIn("Tenets:", out)
        self.assertIn("Requirements:", out)

    def test_local_only_run_on_this_repository_is_under_two_seconds(self):
        start = time.monotonic()
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--no-git", "--no-github", "--skip-validation", "--no-update", "--no-color"],
            cwd=SCRIPT.parents[2], capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertLess(time.monotonic() - start, 2.0)

    def test_full_view_shows_tenet_health_and_requirement_coverage(self):
        out, _ = self.run_script()
        self.assertIn("Active: 2", out)
        self.assertIn("Overdue for review: simple (due 2026-01-01)", out)
        self.assertIn("Declared conflicts: autonomy <-> simple", out)
        self.assertIn("Not cited by any requirement: doubtful", out)
        self.assertIn("Ready without a CIP: 1", out)
        self.assertIn("REQ-0001: One-line install", out)

    def test_tenets_only_shows_just_tenets(self):
        out, _ = self.run_script("--tenets-only")
        self.assertIn("Tenets:", out)
        self.assertNotIn("Requirements:", out)
        self.assertNotIn("CIPs:", out)
        self.assertNotIn("Backlog:", out)
        self.assertIn("Review tenet 'simple'", out)
        self.assertNotIn("Write a CIP", out)

    def test_requirements_only_shows_coverage_not_tenets(self):
        out, _ = self.run_script("--requirements-only")
        self.assertIn("Requirements:", out)
        self.assertNotIn("Tenets:", out)
        self.assertIn("Write a CIP for Ready requirement REQ-0001", out)


if __name__ == "__main__":
    unittest.main()
