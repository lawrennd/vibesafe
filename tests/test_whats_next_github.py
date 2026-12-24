"""
Tests for optional GitHub enrichment in whats-next (CIP-001A).

`gh` is never run: `run_command` and `shutil.which` are patched so each test
states exactly what GitHub "returns".
"""

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from test_support import load_module_from_path

wn = sys.modules.get("scripts.whats_next") or load_module_from_path(
    "scripts.whats_next",
    Path(__file__).resolve().parents[1] / "templates" / "scripts" / "whats_next.py",
)

REPO = {"host": "github.com", "owner": "acme", "name": "widgets"}


def fake_gh(responses, calls=None):
    """Build a run_command stand-in.

    `responses` maps a tuple prefix of the command to (stdout, rc) or to a dict,
    which is returned as JSON with rc 0. Unmatched commands fail with rc 1.
    """
    def _run(command):
        if calls is not None:
            calls.append(list(command))
        for prefix, result in responses.items():
            if tuple(command[:len(prefix)]) == prefix:
                if isinstance(result, (dict, list)):
                    return json.dumps(result), 0
                return result
        return "", 1
    return _run


class TestGithubRefs(unittest.TestCase):
    def test_collects_lists_and_legacy_alias(self):
        refs = wn.github_refs({
            "github_issue": 3,
            "github_issues": [42, "43"],
            "github_prs": 101,
            "github_discussions": "N/A",
        })
        self.assertEqual(refs, {"github_issues": [42, 43, 3], "github_prs": [101]})

    def test_ignores_absent_and_invalid_values(self):
        self.assertEqual(wn.github_refs({"github_issues": [], "github_prs": None}), {})
        self.assertEqual(wn.github_refs({"github_issues": ["abc", True, -1, 0]}), {})
        self.assertEqual(wn.github_refs({"github_issues": "#7"}), {"github_issues": [7]})
        self.assertEqual(wn.github_refs({}), {})

    def test_removes_duplicates_keeping_order(self):
        refs = wn.github_refs({"github_issue": 5, "github_issues": [5, 6]})
        self.assertEqual(refs, {"github_issues": [5, 6]})


class TestRemoteParsing(unittest.TestCase):
    def test_parses_common_remote_forms(self):
        for url in (
            "git@github.com:acme/widgets.git",
            "https://github.com/acme/widgets",
            "https://github.com/acme/widgets.git",
            "ssh://git@github.com/acme/widgets.git",
            "https://user@github.com/acme/widgets.git",
        ):
            with self.subTest(url=url):
                self.assertEqual(wn.github_repo_from_url(url), REPO)

    def test_accepts_github_enterprise_host(self):
        self.assertEqual(
            wn.github_repo_from_url("git@github.example.com:team/tool.git"),
            {"host": "github.example.com", "owner": "team", "name": "tool"},
        )

    def test_rejects_non_github_remotes(self):
        for url in ("", "git@gitlab.com:acme/widgets.git", "/local/path/repo", "https://example.com/a/b"):
            with self.subTest(url=url):
                self.assertIsNone(wn.github_repo_from_url(url))


class TestEligibility(unittest.TestCase):
    def test_eligible_when_gh_remote_and_auth_all_hold(self):
        run = fake_gh({
            ("git", "remote", "get-url", "origin"): ("git@github.com:acme/widgets.git", 0),
            ("gh", "auth", "status"): ("", 0),
        })
        with patch.object(wn.shutil, "which", return_value="/usr/bin/gh"), \
                patch.object(wn, "run_command", side_effect=run):
            self.assertEqual(wn.github_eligible(), REPO)

    def test_not_eligible_without_gh(self):
        with patch.object(wn.shutil, "which", return_value=None), \
                patch.object(wn, "run_command") as run:
            self.assertIsNone(wn.github_eligible())
            run.assert_not_called()

    def test_not_eligible_without_github_remote(self):
        run = fake_gh({("git", "remote", "get-url", "origin"): ("git@gitlab.com:a/b.git", 0)})
        with patch.object(wn.shutil, "which", return_value="/usr/bin/gh"), \
                patch.object(wn, "run_command", side_effect=run):
            self.assertIsNone(wn.github_eligible())

    def test_not_eligible_when_auth_fails(self):
        run = fake_gh({
            ("git", "remote", "get-url", "origin"): ("https://github.com/acme/widgets", 0),
            ("gh", "auth", "status"): ("", 1),
        })
        with patch.object(wn.shutil, "which", return_value="/usr/bin/gh"), \
                patch.object(wn, "run_command", side_effect=run):
            self.assertIsNone(wn.github_eligible())


class TestResolver(unittest.TestCase):
    def test_resolves_issue_pr_and_discussion(self):
        run = fake_gh({
            ("gh", "issue", "view", "42"): {"number": 42, "title": "Bug", "state": "OPEN"},
            ("gh", "pr", "view", "101"): {"number": 101, "title": "Fix", "state": "MERGED"},
            ("gh", "api", "graphql"): {"number": 7, "title": "Design", "closed": True},
        })
        resolver = wn.GitHubResolver(REPO)
        with patch.object(wn, "run_command", side_effect=run):
            self.assertEqual(resolver.view("issue", 42), {"kind": "issue", "number": 42, "title": "Bug", "state": "open"})
            self.assertEqual(resolver.view("pr", 101), {"kind": "pr", "number": 101, "title": "Fix", "state": "merged"})
            self.assertEqual(resolver.view("discussion", 7), {"kind": "discussion", "number": 7, "title": "Design", "state": "closed"})

    def test_passes_repo_to_gh(self):
        calls = []
        resolver = wn.GitHubResolver(REPO)
        with patch.object(wn, "run_command", side_effect=fake_gh({}, calls)):
            resolver.view("issue", 1)
            resolver.view("discussion", 2)
        self.assertIn("acme/widgets", calls[0])
        self.assertIn("owner=acme", calls[1])
        self.assertIn("name=widgets", calls[1])
        self.assertIn("number=2", calls[1])

    def test_enterprise_host_is_passed_through(self):
        calls = []
        resolver = wn.GitHubResolver({"host": "github.example.com", "owner": "t", "name": "r"})
        with patch.object(wn, "run_command", side_effect=fake_gh({}, calls)):
            resolver.view("pr", 1)
            resolver.view("discussion", 2)
        self.assertIn("github.example.com/t/r", calls[0])
        self.assertIn("--hostname", calls[1])

    def test_caches_within_a_run(self):
        calls = []
        run = fake_gh({("gh", "issue", "view"): {"number": 42, "title": "Bug", "state": "OPEN"}}, calls)
        resolver = wn.GitHubResolver(REPO)
        with patch.object(wn, "run_command", side_effect=run):
            resolver.view("issue", 42)
            resolver.view("issue", 42)
        self.assertEqual(len(calls), 1)

    def test_failures_return_none_and_are_cached(self):
        calls = []
        resolver = wn.GitHubResolver(REPO)
        with patch.object(wn, "run_command", side_effect=fake_gh({("gh", "issue"): ("not json", 0)}, calls)):
            self.assertIsNone(resolver.view("issue", 9))
            self.assertIsNone(resolver.view("issue", 9))
            self.assertIsNone(resolver.view("pr", 9))
        self.assertEqual(len(calls), 2)

    def test_budget_caps_gh_calls(self):
        calls = []
        run = fake_gh({("gh", "issue", "view"): {"number": 1, "title": "t", "state": "OPEN"}}, calls)
        resolver = wn.GitHubResolver(REPO, budget=2)
        with patch.object(wn, "run_command", side_effect=run):
            results = [resolver.view("issue", n) for n in (1, 2, 3)]
        self.assertEqual(len(calls), 2)
        self.assertIsNone(results[2])
        self.assertEqual(resolver.skipped, 1)

    def test_unknown_kind_is_ignored(self):
        resolver = wn.GitHubResolver(REPO)
        with patch.object(wn, "run_command") as run:
            self.assertIsNone(resolver.view("wiki", 1))
            run.assert_not_called()


class TestAnnotateAndDisplay(unittest.TestCase):
    def test_annotates_entries_with_refs_only(self):
        linked = {"id": "cip0001", "title": "A", "github": {"github_prs": [101], "github_issues": [42]}}
        plain = {"id": "cip0002", "title": "B"}
        info = {"by_status": {"in_progress": [linked], "proposed": [plain]}}
        run = fake_gh({
            ("gh", "issue", "view", "42"): {"number": 42, "title": "Bug", "state": "OPEN"},
            ("gh", "pr", "view", "101"): {"number": 101, "title": "Fix", "state": "OPEN"},
        })
        with patch.object(wn, "run_command", side_effect=run):
            wn.annotate_github(wn.GitHubResolver(REPO), info)
        self.assertEqual([s["number"] for s in linked["github_state"]], [42, 101])
        self.assertNotIn("github_state", plain)

    def test_annotate_skips_unresolved_refs(self):
        entry = {"github": {"github_issues": [5]}}
        with patch.object(wn, "run_command", side_effect=fake_gh({})):
            wn.annotate_github(wn.GitHubResolver(REPO), {"by_status": {"ready": [entry]}})
        self.assertEqual(entry["github_state"], [])

    def test_annotate_tolerates_empty_info(self):
        wn.annotate_github(wn.GitHubResolver(REPO), {})

    def test_suffix_is_compact(self):
        entry = {"github_state": [
            {"kind": "pr", "number": 16, "title": "A very long pull request title " * 3, "state": "merged"},
            {"kind": "issue", "number": 42, "title": "Bug", "state": "open"},
        ]}
        suffix = wn._github_suffix(entry)
        self.assertIn("PR #16 merged", suffix)
        self.assertIn('issue #42 open "Bug"', suffix)
        self.assertIn("…", suffix)
        self.assertLess(len(suffix), 140)

    def test_suffix_empty_without_state(self):
        self.assertEqual(wn._github_suffix({}), "")
        self.assertEqual(wn._github_suffix({"github_state": []}), "")


class TestScansRecordRefs(unittest.TestCase):
    def setUp(self):
        self.old_cwd = os.getcwd()
        self.tmp = tempfile.mkdtemp()
        os.chdir(self.tmp)
        for d in ("cip", "backlog/features", "coe"):
            os.makedirs(d)

    def tearDown(self):
        os.chdir(self.old_cwd)

    def _write(self, path, frontmatter):
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"---\n{frontmatter}\n---\n\n# Body\n")

    def test_cip_backlog_and_coe_scans_carry_github_refs(self):
        self._write("cip/cip0001.md", 'id: "0001"\ntitle: "A"\nstatus: "In Progress"\ngithub_prs: [101]')
        self._write("cip/cip0002.md", 'id: "0002"\ntitle: "B"\nstatus: "Proposed"')
        self._write("backlog/features/2026-01-01_t.md",
                    'id: "2026-01-01_t"\ntitle: "T"\nstatus: "Completed"\npriority: "Low"\n'
                    'created: "2026-01-01"\nlast_updated: "2026-01-01"\ngithub_issue: 42')
        self._write("coe/2026-01-01_x.md", 'id: "2026-01-01_x"\ntitle: "X"\nstatus: "Open"\ngithub_discussions: [7]')

        cips = wn.scan_cips()
        self.assertEqual(cips["by_status"]["in_progress"][0]["github"], {"github_prs": [101]})
        self.assertNotIn("github", cips["by_status"]["proposed"][0])
        backlog = wn.scan_backlog()
        self.assertEqual(backlog["by_status"]["completed"][0]["github"], {"github_issues": [42]})
        coes = wn.scan_coes()
        self.assertEqual(coes["by_status"]["open"][0]["github"], {"github_discussions": [7]})


class TestMainFlag(unittest.TestCase):
    def _run_main(self, argv):
        with patch.object(sys, "argv", ["whats_next.py", "--no-update", "--skip-validation", "--no-git"] + argv), \
                patch.object(wn, "github_eligible") as eligible, \
                patch("builtins.print"):
            eligible.return_value = None
            wn.main()
        return eligible

    def test_no_github_skips_probe(self):
        self.assertFalse(self._run_main(["--no-github"]).called)

    def test_probe_runs_by_default(self):
        self.assertTrue(self._run_main([]).called)


if __name__ == "__main__":
    unittest.main()
