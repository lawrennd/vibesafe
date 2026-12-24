"""
Tests for the What's Next script.

This module contains tests for the script's functionality, ensuring that it
properly analyzes the repository status, CIPs, and backlog items.
"""

import os
import re
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch, MagicMock
from unittest import mock
from pathlib import Path

# Add repo root to path so we can import test_support
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Load canonical template module under the legacy import name.
from test_support import load_module_from_path

load_module_from_path(
    "scripts.whats_next",
    Path(__file__).resolve().parents[1] / "templates" / "scripts" / "whats_next.py",
)

from scripts.whats_next import (  # pyright: ignore[reportMissingImports]
    extract_frontmatter,
    has_expected_frontmatter,
    run_command,
    get_git_status,
    generate_next_steps,
    scan_requirements,
    normalize_status,
    scan_backlog,
    check_tenet_status,
    run_validation,
    detect_codebase,
    detect_component,
    detect_gaps,
    generate_ai_prompts,
    calculate_days_since_closure,
    get_closed_cips_needing_compression,
    detect_batch_compression_opportunity,
    generate_compression_suggestions,
    load_documentation_spec,
    detect_cip_type,
    get_compression_target,
    generate_documentation_spec_prompts,
    scan_cips,
    scan_coes,
    scan_backlog,
    _load_local_module,
    _render_local_sections,
)


class TestWhatsNextCore(unittest.TestCase):
    """Test the core functionality of the What's Next script."""

    def test_run_command(self):
        """Test the run_command function."""
        # Test a simple command
        output, exit_code = run_command(["echo", "test"])
        self.assertEqual(output, "test")
        self.assertEqual(exit_code, 0)

        # Test a failing command
        output, exit_code = run_command(["ls", "non_existent_directory"])
        self.assertTrue(exit_code != 0)

    def test_run_command_exception(self):
        """If subprocess.run raises, run_command should return exit_code 1."""
        from scripts import whats_next as wn
        with mock.patch("subprocess.run", side_effect=RuntimeError("boom")):
            out, code = wn.run_command(["echo", "x"])
        self.assertEqual(code, 1)
        self.assertIn("Error executing command", out)

    @patch("scripts.whats_next.run_command")
    def test_run_update_scripts_success_and_failure(self, mock_run_command):
        """run_update_scripts should report success and failure for existing scripts."""
        from scripts import whats_next as wn

        # Only treat two scripts as existing
        def exists_side_effect(path: str) -> bool:
            return path in {"backlog/update_index.py", "cip/update_index.py"}

        mock_run_command.side_effect = [
            ("ok", 0),      # backlog/update_index.py
            ("nope", 1),    # cip/update_index.py
        ]

        with mock.patch("os.path.exists", side_effect=exists_side_effect):
            results = wn.run_update_scripts()

        self.assertTrue(any("✓ Updated backlog/update_index.py" in r for r in results))
        self.assertTrue(any("✗ Failed to update cip/update_index.py" in r for r in results))

    @patch("scripts.whats_next.run_command")
    def test_get_git_status(self, mock_run_command):
        """Test the get_git_status function."""
        # Mock the output of git branch --show-current
        mock_run_command.side_effect = [
            ("main", 0),  # git branch --show-current
            ("abc123 commit message 1\ndef456 commit message 2", 0),  # git log
            ("M  file1.txt\n?? file2.txt", 0),  # git status
        ]

        git_info = get_git_status()

        # Check the result
        self.assertEqual(git_info["current_branch"], "main")
        self.assertEqual(len(git_info["recent_commits"]), 2)
        self.assertEqual(git_info["recent_commits"][0]["hash"], "abc123")
        self.assertEqual(git_info["recent_commits"][0]["message"], "commit message 1")
        self.assertEqual(len(git_info["modified_files"]), 1)
        self.assertEqual(git_info["modified_files"][0]["path"], "file1.txt")
        self.assertEqual(len(git_info["untracked_files"]), 1)
        self.assertEqual(git_info["untracked_files"][0], "file2.txt")

    def test_scan_cips_without_frontmatter_uses_regex(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "cip"), exist_ok=True)
            cip_path = os.path.join(tmp, "cip", "cip0001.md")
            with open(cip_path, "w", encoding="utf-8") as f:
                f.write(
                    """# CIP-0001: Regex Title

## Status
- [ ] Proposed
- [x] Accepted
- [ ] Implemented

## Summary
Text
"""
                )

            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                info = scan_cips()
            finally:
                os.chdir(cwd)

        self.assertEqual(info["total"], 1)
        self.assertEqual(len(info["without_frontmatter"]), 1)
        self.assertEqual(info["without_frontmatter"][0]["id"], "cip0001")
        accepted = info["by_status"]["accepted"]
        self.assertEqual(len(accepted), 1)
        self.assertTrue(accepted[0].get("no_frontmatter"))

    def _scan_cips_in(self, files):
        """Write {filename: content} under a temporary cip/ and run scan_cips there."""
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "cip"), exist_ok=True)
            for name, content in files.items():
                with open(os.path.join(tmp, "cip", name), "w", encoding="utf-8") as f:
                    f.write(content)
            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                return scan_cips()
            finally:
                os.chdir(cwd)

    def test_scan_cips_has_all_status_buckets(self):
        """CIP-001C Phase 0: every CIP status allowed by the validator has a bucket."""
        info = self._scan_cips_in({})
        self.assertEqual(
            set(info["by_status"]),
            {"proposed", "accepted", "in_progress", "implemented", "closed", "rejected", "deferred"},
        )

    def test_scan_cips_frontmatter_buckets_each_status(self):
        """CIP-001C Phase 0: In Progress, Rejected and Deferred CIPs are no longer dropped."""
        def cip(cid, status):
            return (
                f'---\nid: "{cid}"\ntitle: "T{cid}"\nstatus: "{status}"\n'
                f'created: "2026-01-01"\nlast_updated: "2026-01-01"\nauthor: "A"\n---\n\n# CIP-{cid}: T{cid}\n'
            )
        info = self._scan_cips_in({
            "cip0001.md": cip("0001", "Proposed"),
            "cip0002.md": cip("0002", "Accepted"),
            "cip0003.md": cip("0003", "In Progress"),
            "cip0004.md": cip("0004", "Implemented"),
            "cip0005.md": cip("0005", "Closed"),
            "cip0006.md": cip("0006", "Rejected"),
            "cip0007.md": cip("0007", "Deferred"),
            "cip0008.md": cip("0008", "in-progress"),
        })
        ids = {k: [c["id"] for c in v] for k, v in info["by_status"].items()}
        self.assertEqual(ids["proposed"], ["cip0001"])
        self.assertEqual(ids["accepted"], ["cip0002"])
        self.assertEqual(ids["in_progress"], ["cip0003", "cip0008"])
        self.assertEqual(ids["implemented"], ["cip0004"])
        self.assertEqual(ids["closed"], ["cip0005"])
        self.assertEqual(ids["rejected"], ["cip0006"])
        self.assertEqual(ids["deferred"], ["cip0007"])
        self.assertEqual(info["by_status"]["in_progress"][0]["title"], "T0003")

    def test_scan_cips_regex_fallback_multiword_and_latest_checked(self):
        """CIP-001C Phase 0: without frontmatter, the last ticked status wins and multi-word statuses parse."""
        info = self._scan_cips_in({
            "cip0001.md": (
                "# CIP-0001: Template Style\n\n## Status\n\n"
                "- [x] Proposed - Initial idea documented\n"
                "- [x] Accepted - Approved, ready to start work\n"
                "- [x] In Progress - Actively being implemented\n"
                "- [ ] Implemented - Work complete\n\n## Summary\n- [x] Closed - not a status line\n"
            ),
        })
        self.assertEqual([c["id"] for c in info["by_status"]["in_progress"]], ["cip0001"])
        self.assertEqual(info["by_status"]["closed"], [])
        self.assertEqual(info["by_status"]["proposed"], [])

    def test_scan_backlog_without_frontmatter_uses_regex(self):
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "backlog", "features"), exist_ok=True)
            task_path = os.path.join(tmp, "backlog", "features", "2026-01-01_test.md")
            with open(task_path, "w", encoding="utf-8") as f:
                f.write(
                    """# Task: Regex Task

- **ID**: 2026-01-01_test
- **Status**: Ready
- **Priority**: High
"""
                )

            cwd = os.getcwd()
            os.chdir(tmp)
            try:
                info = scan_backlog()
            finally:
                os.chdir(cwd)

        self.assertEqual(info["total"], 1)
        self.assertEqual(len(info["without_frontmatter"]), 1)
        self.assertTrue(info["without_frontmatter"][0].get("no_frontmatter"))
        self.assertEqual(len(info["by_status"]["ready"]), 1)
        self.assertEqual(len(info["by_priority"]["high"]), 1)

    def test_extract_frontmatter(self):
        """Test the extract_frontmatter function."""
        # Create a temporary file with frontmatter
        with tempfile.NamedTemporaryFile(mode="w+", delete=False) as temp:
            temp.write("""---
title: Test Title
status: proposed
---

# Test Content
""")
            temp_path = temp.name

        try:
            # Test extracting frontmatter
            frontmatter = extract_frontmatter(temp_path)
            self.assertEqual(frontmatter["title"], "Test Title")
            self.assertEqual(frontmatter["status"], "proposed")
        finally:
            # Clean up
            os.unlink(temp_path)

    def test_has_expected_frontmatter(self):
        """Test the has_expected_frontmatter function."""
        # Create a temporary file with frontmatter
        with tempfile.NamedTemporaryFile(mode="w+", delete=False) as temp:
            temp.write("""---
title: Test Title
status: proposed
---

# Test Content
""")
            temp_path = temp.name

        try:
            # Test with all required keys present
            self.assertTrue(has_expected_frontmatter(temp_path, ["title", "status"]))
            
            # Test with missing key
            self.assertFalse(has_expected_frontmatter(temp_path, ["title", "status", "missing_key"]))
        finally:
            # Clean up
            os.unlink(temp_path)

    def test_scan_requirements(self):
        """Test the scan_requirements function."""
        # Create temporary directory structure
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create requirements directory
            os.makedirs(os.path.join(temp_dir, "requirements"), exist_ok=True)
            
            # Create sample requirement file
            req_file = os.path.join(temp_dir, "requirements/req0001_test.md")
            
            # Write some content to file
            with open(req_file, 'w') as f:
                f.write("# Test Requirement")
            
            # Change to the temporary directory to test
            original_dir = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                # Run the scan_requirements function
                requirements_info = scan_requirements()
                
                # Verify the results
                self.assertTrue(requirements_info['has_framework'])
                # Note: patterns/prompts/examples/integrations are deprecated in simplified requirements framework
                # The new requirements framework just checks for requirements/*.md files
            finally:
                # Change back to original directory
                os.chdir(original_dir)
        
        # Test when ai-requirements directory doesn't exist
        with tempfile.TemporaryDirectory() as temp_dir:
            original_dir = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                requirements_info = scan_requirements()
                self.assertFalse(requirements_info['has_framework'])
                self.assertEqual(len(requirements_info['patterns']), 0)
                self.assertEqual(len(requirements_info['examples']), 0)
                self.assertEqual(sum(len(v) for v in requirements_info['prompts'].values()), 0)
                self.assertEqual(len(requirements_info['integrations']), 0)
            finally:
                os.chdir(original_dir)

    def test_generate_next_steps(self):
        """Test the generate_next_steps function."""
        # Create test data
        git_info = {
            "modified_files": [{"status": "M", "path": "file1.txt"}],
            "untracked_files": ["file2.txt"],
        }
        
        cips_info = {
            "without_frontmatter": [{"id": "cip0001", "title": "Test CIP", "path": "cip/cip0001.md"}],
            "by_status": {
                "proposed": [{"id": "cip0001", "title": "Test CIP"}],
                "accepted": [{"id": "cip0002", "title": "Accepted CIP"}],
                "implemented": [{"id": "cip0003", "title": "Implemented CIP"}],
                "closed": [],
            },
        }
        
        backlog_info = {
            "without_frontmatter": [],
            "by_status": {
                "proposed": [],
                "ready": [],
                "in_progress": [{"id": "2025-01-01_in-progress", "title": "In Progress Item"}],
                "completed": [],
                "abandoned": [],
            },
            "by_priority": {
                "high": [{"id": "2025-01-01_high-priority", "title": "High Priority Item"}],
                "medium": [],
                "low": [],
            },
        }
        
        # Create a temporary directory with a mock requirements structure
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create requirements directory
            os.makedirs(os.path.join(temp_dir, "requirements"), exist_ok=True)
            req_file = os.path.join(temp_dir, "requirements/req0001_test.md")
            with open(req_file, 'w') as f:
                f.write("# Test Requirement")
            
            # Change to the temporary directory
            original_dir = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                # First get the requirements info
                requirements_info = scan_requirements()
                
                # Test generating next steps with requirements framework
                next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info)
                
                # Check requirements-related recommendations (updated for new workflow)
                self.assertTrue(any("Review proposed CIP" in step and "WHAT vs HOW" in step for step in next_steps))
                self.assertTrue(any("requirements" in step.lower() or "requirement" in step.lower() for step in next_steps))
                self.assertTrue(any("Break down accepted CIP" in step and "backlog tasks" in step for step in next_steps))
                self.assertTrue(any("Verify implementation" in step or "consider closing" in step for step in next_steps))
                self.assertTrue(any("Continue work on in-progress backlog item" in step for step in next_steps))
                self.assertTrue(any("Address high priority backlog item" in step for step in next_steps))
                self.assertTrue(any("Commit 2 pending changes" in step for step in next_steps))
                self.assertTrue(any("Add YAML frontmatter to 1 CIP files" in step for step in next_steps))
            finally:
                os.chdir(original_dir)
        
        # Test without ai-requirements directory
        with tempfile.TemporaryDirectory() as temp_dir:
            original_dir = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                # First get the requirements info (which will show no framework)
                requirements_info = scan_requirements()
                
                # Test generating next steps without requirements framework
                next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info)
                
                # Check that it recommends setting up requirements framework
                self.assertTrue(any("requirements framework" in step.lower() for step in next_steps))
            finally:
                os.chdir(original_dir)


def test_scan_requirements_with_framework():
    """Test scanning requirements when the framework exists."""
    with mock.patch('os.path.isdir', return_value=True), \
         mock.patch('os.path.exists', return_value=True):
        
        result = scan_requirements()
        
        assert result['has_framework'] is True
        assert result['has_template'] is True
        # Note: patterns/prompts/integrations/examples/guidance are deprecated in simplified requirements framework
        # The new requirements framework just checks for requirements/*.md files

def test_scan_requirements_without_framework():
    """Test scanning requirements when the framework doesn't exist."""
    with mock.patch('os.path.isdir', return_value=False):
        result = scan_requirements()
        
        assert result['has_framework'] is False
        assert len(result['patterns']) == 0
        assert all(len(prompts) == 0 for prompts in result['prompts'].values())
        assert len(result['integrations']) == 0
        assert len(result['examples']) == 0
        assert len(result['guidance']) == 0

def test_generate_next_steps_with_requirements():
    """Test generating next steps when the requirements framework exists."""
    git_info = {}
    cips_info = {'by_status': {'proposed': [{'id': 'cip0001', 'title': 'Test CIP'}]}}
    backlog_info = {'by_status': {'proposed': [{'id': '2025-01-01_test', 'title': 'Test Backlog'}]}}
    requirements_info = {
        'has_framework': True,
        'has_template': True,
        'patterns': [],
        'prompts': {
            'discovery': [],
            'refinement': [],
            'validation': [],
            'testing': []
        },
        'integrations': [],
        'examples': [],
        'guidance': []
    }
    
    next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info)
    
    # Check that requirement-related steps are included (updated for new workflow)
    # Should suggest reviewing the proposed CIP to check if it's a requirement
    assert any("requirement" in step.lower() for step in next_steps)
    assert any("Review proposed CIP" in step and "WHAT vs HOW" in step for step in next_steps)

def test_generate_next_steps_without_requirements():
    """Test generating next steps when the requirements framework doesn't exist."""
    git_info = {}
    cips_info = {'by_status': {'proposed': []}}
    backlog_info = {'by_status': {'proposed': []}}
    requirements_info = {
        'has_framework': False,
        'has_template': False,
        'patterns': [],
        'prompts': {'discovery': [], 'refinement': [], 'validation': [], 'testing': []},
        'integrations': [],
        'examples': [],
        'guidance': []
    }
    
    next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info)
    
    # Check that a step to create the requirements framework is included
    assert any("Create requirements directory" in step for step in next_steps)

def test_generate_next_steps_with_empty_requirements():
    """Test generating next steps when the requirements framework exists but has no specific tasks."""
    git_info = {}
    cips_info = {'by_status': {'proposed': []}}
    backlog_info = {'by_status': {'proposed': []}}
    requirements_info = {
        'has_framework': True,
        'has_template': True,  # Simplified requirements framework always has template
    }
    
    with mock.patch('scripts.whats_next.scan_coes', return_value={}):
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info)
    
    # Check that general next steps are provided (updated for simplified requirements)
    # When nothing specific is pending, suggest reviewing requirements
    assert any("requirement" in step.lower() for step in next_steps)

def test_cmd_args_requirements_only():
    """Test that the --requirements-only flag works correctly."""
    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.scan_requirements') as mock_scan_req, \
         mock.patch('scripts.whats_next.print_section'), \
         mock.patch('scripts.whats_next.generate_next_steps') as mock_generate, \
         mock.patch('scripts.whats_next.run_update_scripts'), \
         mock.patch('scripts.whats_next.detect_gaps') as mock_gaps, \
         mock.patch('scripts.whats_next.generate_ai_prompts') as mock_prompts, \
         mock.patch('builtins.print'):
        
        # Setup mock args with requirements_only=True
        mock_args.return_value = mock.Mock(
            no_git=False, 
            no_color=False, 
            cip_only=False, 
            backlog_only=False, 
            requirements_only=True, tenets_only=False,
            quiet=False,
            compression_check=False,  # Don't trigger compression check early return
            show_doc_spec=False,  # Avoid truthy auto-created Mock attributes
            no_update=True,
            skip_validation=True
        )
        
        # Setup mock scan_requirements to return a valid result
        mock_scan_req.return_value = {
            'has_framework': True,
            'patterns': ['stakeholder-identification'],
            'prompts': {'discovery': ['discovery-prompt.md'], 'refinement': [], 'validation': [], 'testing': []},
            'integrations': ['backlog-integration'],
            'examples': [],
            'guidance': []
        }
        
        # Setup mock gap detection
        mock_gaps.return_value = {'has_codebase': True, 'has_tenets': True, 'has_requirements': True, 
                                  'has_cips': True, 'has_backlog': True}
        mock_prompts.return_value = []
        
        # Run the main function
        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()
        
        # Verify that generate_next_steps was called with the expected positional arguments.
        # The signature is: (git_info, cips_info, backlog_info, requirements_info,
        #                    tenet_info, validation_info, gaps_info, local_mod, context)
        mock_generate.assert_called_once()
        call_args = mock_generate.call_args[0]
        _, cips_arg, backlog_arg, req_arg, tenet_arg = call_args[:5]
        assert 'by_status' in cips_arg
        assert 'by_status' in backlog_arg
        assert 'by_priority' in backlog_arg
        assert req_arg == mock_scan_req.return_value
        assert isinstance(tenet_arg, dict)  # tenet_info should be a dict


def test_cmd_args_show_doc_spec_missing():
    """Test that --show-doc-spec prints guidance and exits early when missing."""
    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.load_documentation_spec', return_value=None), \
         mock.patch('scripts.whats_next.print_section') as mock_section, \
         mock.patch('scripts.whats_next.generate_next_steps') as mock_generate, \
         mock.patch('builtins.print'):

        mock_args.return_value = mock.Mock(
            no_git=True,
            no_color=True,
            cip_only=False,
            backlog_only=False,
            requirements_only=False, tenets_only=False,
            quiet=False,
            compression_check=False,
            show_doc_spec=True,
            no_update=True,
            skip_validation=True,
        )

        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()

        mock_section.assert_called_once()
        # Should return early: no next steps generated.
        mock_generate.assert_not_called()


def test_cmd_args_show_doc_spec_present_and_shows_targets_and_files():
    """Test --show-doc-spec when a spec exists, including key file existence checks."""
    spec = {
        "documentation": {
            "system": "sphinx",
            "source_dir": "docs/source",
            "targets": {"infrastructure": "docs/source/architecture.md"},
            "compression_guide": "docs/source/compression-guide.md",
        }
    }

    def fake_exists(path: str) -> bool:
        return path in {"docs/source/compression-guide.md"}

    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.load_documentation_spec', return_value=spec), \
         mock.patch('scripts.whats_next.print_section'), \
         mock.patch('os.path.exists', side_effect=fake_exists), \
         mock.patch('builtins.print') as mock_print:

        mock_args.return_value = mock.Mock(
            no_git=True,
            no_color=True,
            cip_only=False,
            backlog_only=False,
            requirements_only=False, tenets_only=False,
            quiet=False,
            compression_check=False,
            show_doc_spec=True,
            no_update=True,
            skip_validation=True,
        )

        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()

        printed = " ".join(" ".join(map(str, c.args)) for c in mock_print.call_args_list)
        assert "Documentation specification found" in printed
        assert "architecture.md" in printed


def test_main_runs_update_scripts_when_enabled():
    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.run_update_scripts', return_value=["✓ Updated backlog/update_index.py"]) as mock_update, \
         mock.patch('scripts.whats_next.check_tenet_status', return_value={"status": "exists", "needs_review": False}), \
         mock.patch('scripts.whats_next.run_validation', return_value={"has_issues": False}), \
         mock.patch('scripts.whats_next.detect_gaps', return_value={"has_codebase": True, "has_tenets": True, "has_requirements": True, "has_cips": True, "has_backlog": True}), \
         mock.patch('scripts.whats_next.generate_ai_prompts', return_value=[]), \
         mock.patch('scripts.whats_next.generate_next_steps', return_value=[]), \
         mock.patch('scripts.whats_next.scan_requirements', return_value={"has_framework": True, "patterns": [], "prompts": {"discovery": [], "refinement": [], "validation": [], "testing": []}, "integrations": [], "examples": [], "guidance": []}), \
         mock.patch('builtins.print'):

        mock_args.return_value = mock.Mock(
            no_git=True,
            no_color=True,
            cip_only=True,  # avoid scanning cips/backlog (IO)
            backlog_only=False,
            requirements_only=False, tenets_only=False,
            quiet=False,
            compression_check=False,
            show_doc_spec=False,
            no_update=False,
            skip_validation=True,
        )

        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()

        mock_update.assert_called_once()


def test_main_displays_in_progress_rejected_deferred_cips():
    """CIP-001C Phase 0: In Progress CIPs are listed; Rejected/Deferred are counted."""
    cips_info = {
        'total': 4, 'with_frontmatter': 4, 'without_frontmatter': [],
        'by_status': {
            'proposed': [], 'accepted': [], 'implemented': [], 'closed': [],
            'in_progress': [{'id': 'cip001C', 'title': 'Work Branches'}],
            'rejected': [{'id': 'cip0003', 'title': 'Gist'}],
            'deferred': [{'id': 'cip000D', 'title': 'Refactor'}, {'id': 'cip000E', 'title': 'Other'}],
        },
    }
    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.scan_cips', return_value=cips_info), \
         mock.patch('scripts.whats_next.scan_coes', return_value={}), \
         mock.patch('scripts.whats_next.run_update_scripts', return_value=[]), \
         mock.patch('scripts.whats_next.check_tenet_status', return_value={"status": "exists", "needs_review": False}), \
         mock.patch('scripts.whats_next.run_validation', return_value={"has_issues": False}), \
         mock.patch('scripts.whats_next.detect_gaps', return_value={"has_codebase": True, "has_tenets": True, "has_requirements": True, "has_cips": True, "has_backlog": True}), \
         mock.patch('scripts.whats_next.generate_ai_prompts', return_value=[]), \
         mock.patch('scripts.whats_next.generate_next_steps', return_value=[]), \
         mock.patch('scripts.whats_next.scan_requirements', return_value={"has_framework": True}), \
         mock.patch('builtins.print') as mock_print:

        mock_args.return_value = mock.Mock(
            no_git=True, no_color=True, cip_only=True, backlog_only=False,
            requirements_only=False, tenets_only=False, quiet=False, compression_check=False,
            show_doc_spec=False, no_update=True, skip_validation=True,
        )

        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()

    printed = "\n".join(str(c.args[0]) for c in mock_print.call_args_list if c.args)
    assert re.search(r"In Progress:\S* 1\b", printed)
    assert "cip001C: Work Branches" in printed
    assert re.search(r"Rejected: 1\b", printed)
    assert re.search(r"Deferred: 2\b", printed)


def test_generate_next_steps_uses_in_progress_cips_from_scan():
    """CIP-001C Phase 0: next-steps recommend continuing an In Progress CIP."""
    cips_info = {'by_status': {
        'proposed': [], 'accepted': [], 'implemented': [], 'closed': [], 'rejected': [], 'deferred': [],
        'in_progress': [{'id': 'cip001C', 'title': 'Work Branches'}],
    }}
    with mock.patch('scripts.whats_next.scan_coes', return_value={}):
        steps = generate_next_steps({}, cips_info, {'by_status': {}}, {'has_framework': True, 'has_template': True})
    assert any("Continue implementing CIP cip001C" in s for s in steps)


def test_cmd_args_compression_check_no_candidates():
    """Test that --compression-check exits early when nothing to compress."""
    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.scan_cips', return_value={'by_status': {'closed': []}}), \
         mock.patch('scripts.whats_next.get_closed_cips_needing_compression', return_value=[]), \
         mock.patch('scripts.whats_next.print_section') as mock_section, \
         mock.patch('builtins.print') as mock_print:

        mock_args.return_value = mock.Mock(
            no_git=True,
            no_color=True,
            cip_only=False,
            backlog_only=False,
            requirements_only=False, tenets_only=False,
            quiet=False,
            compression_check=True,
            show_doc_spec=False,
            no_update=True,
            skip_validation=True,
        )

        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()

        mock_section.assert_called_once()
        # Should include the "No closed CIPs need compression" message somewhere.
        printed = " ".join(" ".join(map(str, c.args)) for c in mock_print.call_args_list)
        assert "No closed CIPs need compression" in printed


def test_cmd_args_compression_check_with_candidates():
    """Test --compression-check prints candidates and batch hint."""
    candidates = [
        {
            "id": "cip0001",
            "title": "Test CIP",
            "days_since_closure": 5,
            "priority": "high",
            "compressed": False,
        }
    ]

    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.scan_cips', return_value={'by_status': {'closed': candidates}}), \
         mock.patch('scripts.whats_next.get_closed_cips_needing_compression', return_value=candidates), \
         mock.patch('scripts.whats_next.detect_batch_compression_opportunity', return_value=True), \
         mock.patch('scripts.whats_next.print_section') as mock_section, \
         mock.patch('builtins.print') as mock_print:

        mock_args.return_value = mock.Mock(
            no_git=True,
            no_color=True,
            cip_only=False,
            backlog_only=False,
            requirements_only=False, tenets_only=False,
            quiet=False,
            compression_check=True,
            show_doc_spec=False,
            no_update=True,
            skip_validation=True,
        )

        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()

        mock_section.assert_called_once()
        printed = " ".join(" ".join(map(str, c.args)) for c in mock_print.call_args_list)
        assert "Batch compression opportunity" in printed


class TestStatusNormalization(unittest.TestCase):
    """Test the status normalization functionality in What's Next script."""

    def test_normalize_status(self):
        """Test the normalize_status function directly."""
        # Test various input formats
        self.assertEqual(normalize_status('Ready'), 'ready')
        self.assertEqual(normalize_status('In Progress'), 'in_progress')
        self.assertEqual(normalize_status('Proposed'), 'proposed')
        self.assertEqual(normalize_status('completed'), 'completed')
        self.assertEqual(normalize_status('ABANDONED'), 'abandoned')
        self.assertEqual(normalize_status('Superseded'), 'superseded')
        self.assertEqual(normalize_status('SUPERSEDED'), 'superseded')
        
        # Test edge cases
        self.assertIsNone(normalize_status(''))
        self.assertIsNone(normalize_status(None))
        
        # Test hyphens and mixed separators
        self.assertEqual(normalize_status('in-progress'), 'in_progress')
        self.assertEqual(normalize_status('Ready-To-Start'), 'ready_to_start')

    def test_scan_backlog_status_normalization(self):
        """Test that scan_backlog correctly normalizes status values."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create mock backlog directory structure
            backlog_dir = os.path.join(temp_dir, 'backlog')
            features_dir = os.path.join(backlog_dir, 'features')
            os.makedirs(features_dir)
            
            # Create test files with different status formats
            test_files = [
                {
                    'name': '2025-07-26_test-ready.md',
                    'content': '''---
id: "2025-07-26_test-ready"
title: "Test Ready Task"
status: "Ready"
priority: "High"
---

# Task: Test Ready Task
''',
                    'expected_status': 'ready'
                },
                {
                    'name': '2025-07-26_test-in-progress.md',
                    'content': '''---
id: "2025-07-26_test-in-progress"
title: "Test In Progress Task"
status: "In Progress"
priority: "Medium"
---

# Task: Test In Progress Task
''',
                    'expected_status': 'in_progress'
                },
                {
                    'name': '2025-07-26_test-lowercase.md',
                    'content': '''---
id: "2025-07-26_test-lowercase"
title: "Test Lowercase Task"
status: "proposed"
priority: "Low"
---

# Task: Test Lowercase Task
''',
                    'expected_status': 'proposed'
                },
                {
                    'name': '2025-07-26_test-superseded.md',
                    'content': '''---
id: "2025-07-26_test-superseded"
title: "Test Superseded Task"
status: "Superseded"
priority: "Medium"
---

# Task: Test Superseded Task
''',
                    'expected_status': 'superseded'
                }
            ]
            
            # Create test files
            for test_file in test_files:
                file_path = os.path.join(features_dir, test_file['name'])
                with open(file_path, 'w') as f:
                    f.write(test_file['content'])
            
            # Mock the current working directory to our temp directory
            original_cwd = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                # Run scan_backlog
                backlog_info = scan_backlog()
                
                # Verify that all files were processed
                self.assertEqual(backlog_info['total'], 4)
                self.assertEqual(backlog_info['with_frontmatter'], 4)
                
                # Verify that status values were normalized correctly
                ready_tasks = backlog_info['by_status']['ready']
                in_progress_tasks = backlog_info['by_status']['in_progress']
                proposed_tasks = backlog_info['by_status']['proposed']
                superseded_tasks = backlog_info['by_status']['superseded']
                
                self.assertEqual(len(ready_tasks), 1)
                self.assertEqual(ready_tasks[0]['title'], 'Test Ready Task')
                
                self.assertEqual(len(in_progress_tasks), 1)
                self.assertEqual(in_progress_tasks[0]['title'], 'Test In Progress Task')
                
                self.assertEqual(len(proposed_tasks), 1)
                self.assertEqual(proposed_tasks[0]['title'], 'Test Lowercase Task')
                
                self.assertEqual(len(superseded_tasks), 1)
                self.assertEqual(superseded_tasks[0]['title'], 'Test Superseded Task')
                
            finally:
                os.chdir(original_cwd)

    def test_scan_backlog_old_format_status_normalization(self):
        """Test that scan_backlog correctly normalizes status in old format files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            # Create mock backlog directory structure
            backlog_dir = os.path.join(temp_dir, 'backlog')
            features_dir = os.path.join(backlog_dir, 'features')
            os.makedirs(features_dir)
            
            # Create test file with old format
            file_path = os.path.join(features_dir, '2025-07-26_test-old-format.md')
            with open(file_path, 'w') as f:
                f.write('''# Task: Test Old Format Task

- **ID**: 2025-07-26_test-old-format
- **Title**: Test Old Format Task
- **Status**: In Progress
- **Priority**: High
- **Created**: 2025-07-26
- **Last Updated**: 2025-07-26

Content goes here.
''')
            
            # Mock the current working directory to our temp directory
            original_cwd = os.getcwd()
            os.chdir(temp_dir)
            
            try:
                # Run scan_backlog
                backlog_info = scan_backlog()
                
                # Verify that the file was processed
                self.assertEqual(backlog_info['total'], 1)
                self.assertEqual(backlog_info['with_frontmatter'], 0)  # No frontmatter
                self.assertEqual(len(backlog_info['without_frontmatter']), 1)
                
                # Verify that status was normalized (old format processing doesn't normalize yet)
                # The old format status extraction will need updates for full normalization
                
            finally:
                os.chdir(original_cwd)

    def test_cross_script_consistency(self):
        """Test that both update_index.py and whats_next.py normalize status consistently."""
        # Test that both normalize_status functions behave identically
        test_cases = [
            'Ready',
            'In Progress', 
            'Proposed',
            'completed',
            'ABANDONED',
            'Superseded',
            'SUPERSEDED',
            'in-progress',
            '',
            None
        ]

        # Load the canonical template implementation under a simple module name.
        from test_support import load_module_from_path

        update_index = load_module_from_path(
            "update_index",
            Path(__file__).resolve().parents[1]
            / "templates"
            / "backlog"
            / "update_index.py",
        )
        
        for test_case in test_cases:
            whats_next_result = normalize_status(test_case)
            update_index_result = update_index.normalize_status(test_case)
            
            self.assertEqual(
                whats_next_result, 
                update_index_result,
                f"Inconsistent normalization for '{test_case}': "
                f"whats_next='{whats_next_result}' vs update_index='{update_index_result}'"
            )


class TestTenetStatus(unittest.TestCase):
    """Test the tenet status checking functionality."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.test_dir)

    def tearDown(self):
        """Clean up test fixtures."""
        os.chdir(self.original_dir)
        import shutil
        shutil.rmtree(self.test_dir)

    def test_check_tenet_status_missing_directory(self):
        """Test check_tenet_status when tenets directory doesn't exist."""
        result = check_tenet_status()
        
        self.assertEqual(result['status'], 'missing')
        self.assertEqual(result['count'], 0)
        self.assertFalse(result['needs_review'])
        self.assertIn('No tenets directory found', result['message'])

    def test_check_tenet_status_empty_directory(self):
        """Test check_tenet_status when tenets directory exists but has no project tenets."""
        # Create tenets directory with only system files
        tenets_dir = Path('tenets')
        tenets_dir.mkdir()
        
        # Add system files that should be ignored
        (tenets_dir / 'README.md').write_text('System readme')
        (tenets_dir / 'tenet_template.md').write_text('Template')
        (tenets_dir / 'combine_tenets.py').write_text('# Script')
        
        # Add vibesafe subdirectory (should be ignored)
        vibesafe_dir = tenets_dir / 'vibesafe'
        vibesafe_dir.mkdir()
        (vibesafe_dir / 'user-autonomy.md').write_text('VibeSafe tenet')
        
        result = check_tenet_status()
        
        self.assertEqual(result['status'], 'empty')
        self.assertEqual(result['count'], 0)
        self.assertFalse(result['needs_review'])

    def test_check_tenet_status_with_project_tenets_fresh(self):
        """Test check_tenet_status with fresh project tenets."""
        # Create tenets directory with project tenets
        tenets_dir = Path('tenets')
        tenets_dir.mkdir()
        
        # Add project tenets
        (tenets_dir / 'my-tenet.md').write_text('My project tenet')
        (tenets_dir / 'another-tenet.md').write_text('Another tenet')
        
        result = check_tenet_status(review_period_days=180)
        
        self.assertEqual(result['status'], 'exists')
        self.assertEqual(result['count'], 2)
        self.assertFalse(result['needs_review'])
        self.assertIsNotNone(result['days_since_modification'])
        self.assertLess(result['days_since_modification'], 1)  # Just created
        self.assertEqual(len(result['files']), 2)

    def test_check_tenet_status_with_old_tenets(self):
        """Test check_tenet_status with old tenets that need review."""
        import time
        
        # Create tenets directory with project tenets
        tenets_dir = Path('tenets')
        tenets_dir.mkdir()
        
        # Add project tenet
        tenet_file = tenets_dir / 'my-tenet.md'
        tenet_file.write_text('My project tenet')
        
        # Modify the file's timestamp to be 200 days ago
        old_time = time.time() - (200 * 24 * 60 * 60)  # 200 days ago
        os.utime(tenet_file, (old_time, old_time))
        
        result = check_tenet_status(review_period_days=180)
        
        self.assertEqual(result['status'], 'exists')
        self.assertEqual(result['count'], 1)
        self.assertTrue(result['needs_review'])
        self.assertGreater(result['days_since_modification'], 180)
        self.assertEqual(result['review_period_days'], 180)

    def test_check_tenet_status_custom_review_period(self):
        """Test check_tenet_status with custom review period."""
        import time
        
        # Create tenets directory with project tenets
        tenets_dir = Path('tenets')
        tenets_dir.mkdir()
        
        # Add project tenet
        tenet_file = tenets_dir / 'my-tenet.md'
        tenet_file.write_text('My project tenet')
        
        # Modify the file's timestamp to be 100 days ago
        old_time = time.time() - (100 * 24 * 60 * 60)  # 100 days ago
        os.utime(tenet_file, (old_time, old_time))
        
        # With default period (180 days), should not need review
        result_180 = check_tenet_status(review_period_days=180)
        self.assertFalse(result_180['needs_review'])
        
        # With 90-day period, should need review
        result_90 = check_tenet_status(review_period_days=90)
        self.assertTrue(result_90['needs_review'])
        self.assertEqual(result_90['review_period_days'], 90)

    def test_check_tenet_status_nested_tenets(self):
        """Test check_tenet_status with nested project tenet directories."""
        # Create tenets directory with nested project tenets
        tenets_dir = Path('tenets')
        tenets_dir.mkdir()
        
        # Add project tenets in subdirectory (not vibesafe)
        project_dir = tenets_dir / 'my-project'
        project_dir.mkdir()
        (project_dir / 'tenet1.md').write_text('Project tenet 1')
        (project_dir / 'tenet2.md').write_text('Project tenet 2')
        
        # Also add some system files (should be ignored)
        (tenets_dir / 'README.md').write_text('System readme')
        
        # Add vibesafe subdirectory (should be ignored)
        vibesafe_dir = tenets_dir / 'vibesafe'
        vibesafe_dir.mkdir()
        (vibesafe_dir / 'user-autonomy.md').write_text('VibeSafe tenet')
        
        result = check_tenet_status()
        
        self.assertEqual(result['status'], 'exists')
        self.assertEqual(result['count'], 2)  # Only the 2 in my-project
        self.assertEqual(len(result['files']), 2)
        # Check that vibesafe tenets are not included
        self.assertTrue(all('vibesafe' not in f for f in result['files']))

    def test_check_tenet_status_multiple_ages(self):
        """Test check_tenet_status with tenets of different ages."""
        import time
        
        # Create tenets directory with project tenets
        tenets_dir = Path('tenets')
        tenets_dir.mkdir()
        
        # Add fresh tenet
        fresh_tenet = tenets_dir / 'fresh-tenet.md'
        fresh_tenet.write_text('Fresh tenet')
        
        # Add old tenet
        old_tenet = tenets_dir / 'old-tenet.md'
        old_tenet.write_text('Old tenet')
        old_time = time.time() - (200 * 24 * 60 * 60)  # 200 days ago
        os.utime(old_tenet, (old_time, old_time))
        
        result = check_tenet_status(review_period_days=180)
        
        self.assertEqual(result['status'], 'exists')
        self.assertEqual(result['count'], 2)
        # Should report based on newest modification (fresh tenet)
        self.assertLess(result['days_since_modification'], 1)
        self.assertFalse(result['needs_review'])  # Because newest is fresh


class TestGenerateNextStepsWithTenets(unittest.TestCase):
    """Test next steps generation with tenet information."""

    def test_generate_next_steps_with_missing_tenets(self):
        """Test that missing tenets appear in next steps."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': [], 'completed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = {'status': 'missing', 'needs_review': False}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info)
        
        # Should suggest creating tenets
        tenet_suggestions = [step for step in next_steps if 'tenet' in step.lower()]
        self.assertGreater(len(tenet_suggestions), 0)
        self.assertTrue(any('create' in step.lower() for step in tenet_suggestions))

    def test_generate_next_steps_with_empty_tenets(self):
        """Test that empty tenet directory appears in next steps."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': [], 'completed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = {'status': 'empty', 'needs_review': False}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info)
        
        # Should suggest creating first tenet
        tenet_suggestions = [step for step in next_steps if 'tenet' in step.lower()]
        self.assertGreater(len(tenet_suggestions), 0)
        self.assertTrue(any('first' in step.lower() for step in tenet_suggestions))

    def test_generate_next_steps_with_stale_tenets(self):
        """Test that stale tenets appear in next steps."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': [], 'completed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = {'status': 'exists', 'needs_review': True, 'count': 3}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info)
        
        # Should suggest reviewing tenets
        tenet_suggestions = [step for step in next_steps if 'tenet' in step.lower()]
        self.assertGreater(len(tenet_suggestions), 0)
        self.assertTrue(any('review' in step.lower() for step in tenet_suggestions))

    def test_generate_next_steps_with_fresh_tenets(self):
        """Test that fresh tenets don't appear in next steps."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': [], 'completed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = {'status': 'exists', 'needs_review': False, 'count': 3}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info)
        
        # Should NOT suggest anything about tenets
        tenet_suggestions = [step for step in next_steps if 'tenet' in step.lower()]
        self.assertEqual(len(tenet_suggestions), 0)

    def test_generate_next_steps_without_tenet_info(self):
        """Test that next steps still work without tenet info (backwards compatibility)."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': [], 'completed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        
        # Call without tenet_info
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, None)
        
        # Should still return next steps (shouldn't crash)
        self.assertIsInstance(next_steps, list)


class TestValidationIntegration(unittest.TestCase):
    """Test validation integration in whats_next script."""
    
    def test_generate_next_steps_with_validation_errors(self):
        """Test that validation errors appear as first next step."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = None
        validation_info = {'error_count': 10, 'warning_count': 5, 'has_issues': True, 'exit_code': 1}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info, validation_info)
        
        # Validation errors should be first next step
        self.assertGreater(len(next_steps), 0)
        first_step = next_steps[0]
        self.assertIn('10', first_step)  # Error count
        self.assertIn('validation', first_step.lower())
        self.assertIn('--fix', first_step)
    
    def test_generate_next_steps_with_validation_warnings_only(self):
        """Test that validation warnings appear when no errors."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = None
        validation_info = {'error_count': 0, 'warning_count': 3, 'has_issues': True, 'exit_code': 0}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info, validation_info)
        
        # Should have validation warning step
        validation_steps = [step for step in next_steps if 'validation' in step.lower() and 'warning' in step.lower()]
        self.assertGreater(len(validation_steps), 0)
        self.assertTrue(any('3' in step for step in validation_steps))  # Warning count
    
    def test_generate_next_steps_without_validation_issues(self):
        """Test that no validation step appears when validation passes."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = None
        validation_info = {'error_count': 0, 'warning_count': 0, 'has_issues': False, 'exit_code': 0}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info, validation_info)
        
        # Should NOT have validation steps
        validation_steps = [step for step in next_steps if 'validation' in step.lower()]
        self.assertEqual(len(validation_steps), 0)
    
    def test_generate_next_steps_with_validation_error(self):
        """Test that validation errors are handled gracefully."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = None
        validation_info = {'error': 'Validator script not found'}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info, validation_info)
        
        # Should still generate next steps (graceful degradation)
        self.assertIsInstance(next_steps, list)
        # Should NOT crash or include validation steps
        validation_steps = [step for step in next_steps if 'validation' in step.lower()]
        self.assertEqual(len(validation_steps), 0)
    
    def test_generate_next_steps_without_validation_info(self):
        """Test backwards compatibility when validation_info is None."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = None
        
        # Call without validation_info (backwards compatibility)
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info, None)
        
        # Should still work
        self.assertIsInstance(next_steps, list)


class TestGapDetection(unittest.TestCase):
    """Test gap detection and AI prompt generation."""
    
    def setUp(self):
        """Set up test environment."""
        self.original_dir = Path.cwd()
        self.test_dir = Path(tempfile.mkdtemp(prefix="test_gap_"))
        os.chdir(self.test_dir)
    
    def tearDown(self):
        """Clean up test environment."""
        os.chdir(self.original_dir)
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_detect_codebase_with_python_files(self):
        """Test codebase detection with Python files."""
        # Create source directory with Python files
        src_dir = Path("src")
        src_dir.mkdir()
        (src_dir / "main.py").write_text("print('hello')")
        
        self.assertTrue(detect_codebase())
    
    def test_detect_codebase_with_javascript_files(self):
        """Test codebase detection with JavaScript files."""
        # Create app directory with JS files
        app_dir = Path("app")
        app_dir.mkdir()
        (app_dir / "index.js").write_text("console.log('hello');")
        
        self.assertTrue(detect_codebase())
    
    def test_detect_codebase_without_source_files(self):
        """Test codebase detection without source files."""
        # Create only documentation
        Path("README.md").write_text("# Project")
        
        self.assertFalse(detect_codebase())
    
    def test_detect_codebase_with_package_structure(self):
        """Test codebase detection with Python package structure."""
        # Create myproject/myproject/__init__.py structure
        package_dir = Path("myproject") / "myproject"
        package_dir.mkdir(parents=True)
        (package_dir / "__init__.py").write_text("# Package")
        (package_dir / "core.py").write_text("def main(): pass")
        
        self.assertTrue(detect_codebase())
    
    def test_detect_codebase_excludes_vibesafe_scripts(self):
        """Test that VibeSafe scripts directory doesn't count as user codebase."""
        # Create VibeSafe scripts directory
        scripts_dir = Path("scripts")
        scripts_dir.mkdir()
        (scripts_dir / "whats_next.py").write_text("# VibeSafe script")
        (scripts_dir / "validate_vibesafe_structure.py").write_text("# VibeSafe script")
        
        # Should NOT detect codebase (these are VibeSafe system files)
        self.assertFalse(detect_codebase())
    
    def test_detect_codebase_excludes_venv(self):
        """Test that virtual environment doesn't count as codebase."""
        # Create .venv-vibesafe with Python files
        venv_dir = Path(".venv-vibesafe") / "lib" / "python3.9"
        venv_dir.mkdir(parents=True)
        (venv_dir / "site.py").write_text("# Python stdlib")
        
        self.assertFalse(detect_codebase())
    
    def test_detect_codebase_with_user_code_and_vibesafe(self):
        """Test codebase detection when both user code and VibeSafe exist."""
        # Create VibeSafe scripts
        scripts_dir = Path("scripts")
        scripts_dir.mkdir()
        (scripts_dir / "whats_next.py").write_text("# VibeSafe script")
        
        # Create user code
        src_dir = Path("src")
        src_dir.mkdir()
        (src_dir / "app.py").write_text("# User code")
        
        # Should detect codebase (user has source code)
        self.assertTrue(detect_codebase())
    
    def test_detect_component_missing(self):
        """Test component detection when directory doesn't exist."""
        self.assertFalse(detect_component('tenets'))
    
    def test_detect_component_empty(self):
        """Test component detection with only system files."""
        tenets_dir = Path("tenets")
        tenets_dir.mkdir()
        (tenets_dir / "README.md").write_text("# Tenets")
        (tenets_dir / "tenet_template.md").write_text("# Template")
        
        self.assertFalse(detect_component('tenets'))
    
    def test_detect_component_with_user_content(self):
        """Test component detection with user content."""
        tenets_dir = Path("tenets")
        tenets_dir.mkdir()
        (tenets_dir / "README.md").write_text("# Tenets")
        (tenets_dir / "my-tenet.md").write_text("# My Tenet")
        
        self.assertTrue(detect_component('tenets'))
    
    def test_detect_gaps_all_missing(self):
        """Test gap detection when all components are missing."""
        gaps = detect_gaps()
        
        self.assertFalse(gaps['has_codebase'])
        self.assertFalse(gaps['has_tenets'])
        self.assertFalse(gaps['has_requirements'])
        self.assertFalse(gaps['has_cips'])
        self.assertFalse(gaps['has_backlog'])
    
    def test_detect_gaps_with_codebase_only(self):
        """Test gap detection with codebase but no VibeSafe components."""
        src_dir = Path("src")
        src_dir.mkdir()
        (src_dir / "main.py").write_text("print('hello')")
        
        gaps = detect_gaps()
        
        self.assertTrue(gaps['has_codebase'])
        self.assertFalse(gaps['has_tenets'])
        self.assertFalse(gaps['has_requirements'])
        self.assertFalse(gaps['has_cips'])
        self.assertFalse(gaps['has_backlog'])
    
    def test_detect_gaps_with_all_components(self):
        """Test gap detection when all components exist."""
        # Create codebase
        src_dir = Path("src")
        src_dir.mkdir()
        (src_dir / "main.py").write_text("print('hello')")
        
        # Create all components with user content
        for component_dir in ['tenets', 'requirements', 'cip', 'backlog/features']:
            Path(component_dir).mkdir(parents=True)
            (Path(component_dir) / "user-file.md").write_text("# User Content")
        
        gaps = detect_gaps()
        
        self.assertTrue(gaps['has_codebase'])
        self.assertTrue(gaps['has_tenets'])
        self.assertTrue(gaps['has_requirements'])
        self.assertTrue(gaps['has_cips'])
        self.assertTrue(gaps['has_backlog'])
    
    def test_generate_ai_prompts_for_tenets(self):
        """Test AI prompt generation for missing tenets."""
        gaps = {
            'has_codebase': True,
            'has_tenets': False,
            'has_requirements': False,
            'has_cips': False,
            'has_backlog': False
        }
        
        prompts = generate_ai_prompts(gaps)
        
        self.assertEqual(len(prompts), 1)
        self.assertEqual(prompts[0]['type'], 'create_tenets')
        self.assertEqual(prompts[0]['priority'], 'high')
        self.assertIn('tenets', prompts[0]['title'].lower())
        self.assertIn('codebase', prompts[0]['prompt'].lower())
    
    def test_generate_ai_prompts_for_requirements(self):
        """Test AI prompt generation for extracting requirements from CIPs."""
        gaps = {
            'has_codebase': True,
            'has_tenets': True,
            'has_requirements': False,
            'has_cips': True,
            'has_backlog': False
        }
        
        prompts = generate_ai_prompts(gaps)
        
        self.assertEqual(len(prompts), 1)
        self.assertEqual(prompts[0]['type'], 'extract_requirements')
        self.assertEqual(prompts[0]['priority'], 'high')
        self.assertIn('requirements', prompts[0]['title'].lower())
        self.assertIn('WHAT', prompts[0]['prompt'])
    
    def test_generate_ai_prompts_for_cips(self):
        """Test AI prompt generation for creating CIPs."""
        gaps = {
            'has_codebase': True,
            'has_tenets': True,
            'has_requirements': True,
            'has_cips': False,
            'has_backlog': False
        }
        
        prompts = generate_ai_prompts(gaps)
        
        self.assertEqual(len(prompts), 1)
        self.assertEqual(prompts[0]['type'], 'create_cips')
        self.assertEqual(prompts[0]['priority'], 'medium')
        self.assertIn('CIP', prompts[0]['title'])
        self.assertIn('HOW', prompts[0]['prompt'])
    
    def test_generate_ai_prompts_for_backlog(self):
        """Test AI prompt generation for creating backlog."""
        gaps = {
            'has_codebase': True,
            'has_tenets': True,
            'has_requirements': True,
            'has_cips': True,
            'has_backlog': False
        }
        
        prompts = generate_ai_prompts(gaps)
        
        self.assertEqual(len(prompts), 1)
        self.assertEqual(prompts[0]['type'], 'create_backlog')
        self.assertEqual(prompts[0]['priority'], 'medium')
        self.assertIn('backlog', prompts[0]['title'].lower())
        self.assertIn('tasks', prompts[0]['prompt'].lower())
    
    def test_generate_ai_prompts_bootstrap_all(self):
        """Test AI prompt generation for bootstrapping from scratch."""
        gaps = {
            'has_codebase': True,
            'has_tenets': False,
            'has_requirements': False,
            'has_cips': False,
            'has_backlog': False
        }
        
        prompts = generate_ai_prompts(gaps)
        
        self.assertEqual(len(prompts), 1)
        self.assertEqual(prompts[0]['type'], 'create_tenets')  # Should suggest starting with tenets
        self.assertIn('tenets', prompts[0]['title'].lower())
    
    def test_generate_ai_prompts_no_suggestions(self):
        """Test AI prompt generation when no suggestions needed."""
        gaps = {
            'has_codebase': True,
            'has_tenets': True,
            'has_requirements': True,
            'has_cips': True,
            'has_backlog': True
        }
        
        prompts = generate_ai_prompts(gaps)
        
        self.assertEqual(len(prompts), 0)
    
    def test_generate_next_steps_with_gaps(self):
        """Test that gap detection appears in next steps."""
        git_info = {}
        cips_info = {'by_status': {'proposed': [], 'accepted': []}}
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        tenet_info = None
        validation_info = None
        
        gaps = {
            'has_codebase': True,
            'has_tenets': False,
            'has_requirements': False,
            'has_cips': False,
            'has_backlog': False
        }
        ai_prompts = generate_ai_prompts(gaps)
        gaps_info = {'gaps': gaps, 'prompts': ai_prompts}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, 
                                        tenet_info, validation_info, gaps_info)
        
        # Should have AI prompt suggestions
        self.assertGreater(len(next_steps), 0)
        # Should contain tenet-related suggestions
        next_steps_text = ' '.join(next_steps)
        self.assertIn('tenet', next_steps_text.lower())


class TestCompressionDetection(unittest.TestCase):
    """Test compression detection functionality (CIP-0013 Phase 2)."""
    
    def test_calculate_days_since_closure_valid_date(self):
        """Test days calculation with valid date."""
        from datetime import datetime, timedelta
        
        # Test with a date 10 days ago
        ten_days_ago = (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d')
        days = calculate_days_since_closure(ten_days_ago)
        
        self.assertIsNotNone(days)
        self.assertEqual(days, 10)
    
    def test_calculate_days_since_closure_today(self):
        """Test days calculation with today's date."""
        from datetime import datetime
        
        today = datetime.now().strftime('%Y-%m-%d')
        days = calculate_days_since_closure(today)
        
        self.assertIsNotNone(days)
        self.assertEqual(days, 0)
    
    def test_calculate_days_since_closure_invalid_date(self):
        """Test days calculation with invalid date."""
        days = calculate_days_since_closure('not-a-date')
        self.assertIsNone(days)
    
    def test_calculate_days_since_closure_empty_string(self):
        """Test days calculation with empty string."""
        days = calculate_days_since_closure('')
        self.assertIsNone(days)
    
    def test_calculate_days_since_closure_none(self):
        """Test days calculation with None."""
        days = calculate_days_since_closure(None)
        self.assertIsNone(days)
    
    def test_calculate_days_since_closure_wrong_format(self):
        """Test days calculation with wrong date format."""
        days = calculate_days_since_closure('01/08/2026')  # MM/DD/YYYY instead of YYYY-MM-DD
        self.assertIsNone(days)
    
    def test_get_closed_cips_needing_compression_empty_cips(self):
        """Test compression detection with no CIPs."""
        cips_info = {'by_status': {'closed': []}}
        candidates = get_closed_cips_needing_compression(cips_info)
        
        self.assertEqual(len(candidates), 0)
    
    def test_get_closed_cips_needing_compression_all_compressed(self):
        """Test compression detection when all CIPs are compressed."""
        from datetime import datetime, timedelta
        
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Test CIP',
                        'last_updated': yesterday,
                        'compressed': True,
                        'priority': 'high'
                    }
                ]
            }
        }
        
        candidates = get_closed_cips_needing_compression(cips_info)
        
        # Should filter out compressed CIPs
        self.assertEqual(len(candidates), 0)
    
    def test_get_closed_cips_needing_compression_uncompressed(self):
        """Test compression detection with uncompressed CIPs."""
        from datetime import datetime, timedelta
        
        five_days_ago = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Test CIP 1',
                        'last_updated': five_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    }
                ]
            }
        }
        
        candidates = get_closed_cips_needing_compression(cips_info)
        
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]['id'], 'cip0001')
        self.assertEqual(candidates[0]['days_since_closure'], 5)
        self.assertEqual(candidates[0]['priority'], 'high')
    
    def test_get_closed_cips_needing_compression_missing_compressed_field(self):
        """Test that missing 'compressed' field is treated as False."""
        from datetime import datetime, timedelta
        
        yesterday = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Test CIP',
                        'last_updated': yesterday,
                        # compressed field missing
                        'priority': 'medium'
                    }
                ]
            }
        }
        
        candidates = get_closed_cips_needing_compression(cips_info)
        
        # Should include CIP (missing field treated as False)
        self.assertEqual(len(candidates), 1)
        self.assertEqual(candidates[0]['id'], 'cip0001')
    
    def test_get_closed_cips_needing_compression_priority_sorting(self):
        """Test that CIPs are sorted by priority (high first)."""
        from datetime import datetime, timedelta
        
        five_days_ago = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Low Priority',
                        'last_updated': five_days_ago,
                        'compressed': False,
                        'priority': 'low'
                    },
                    {
                        'id': 'cip0002',
                        'title': 'High Priority',
                        'last_updated': five_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    },
                    {
                        'id': 'cip0003',
                        'title': 'Medium Priority',
                        'last_updated': five_days_ago,
                        'compressed': False,
                        'priority': 'medium'
                    }
                ]
            }
        }
        
        candidates = get_closed_cips_needing_compression(cips_info)
        
        # Should be sorted: high, medium, low
        self.assertEqual(len(candidates), 3)
        self.assertEqual(candidates[0]['id'], 'cip0002')  # high
        self.assertEqual(candidates[1]['id'], 'cip0003')  # medium
        self.assertEqual(candidates[2]['id'], 'cip0001')  # low
    
    def test_get_closed_cips_needing_compression_age_sorting_within_priority(self):
        """Test that CIPs are sorted by age within same priority."""
        from datetime import datetime, timedelta
        
        two_days_ago = (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')
        ten_days_ago = (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Recent High',
                        'last_updated': two_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    },
                    {
                        'id': 'cip0002',
                        'title': 'Old High',
                        'last_updated': ten_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    }
                ]
            }
        }
        
        candidates = get_closed_cips_needing_compression(cips_info)
        
        # Within same priority, older should come first
        self.assertEqual(len(candidates), 2)
        self.assertEqual(candidates[0]['id'], 'cip0002')  # 10 days old
        self.assertEqual(candidates[1]['id'], 'cip0001')  # 2 days old
    
    def test_detect_batch_compression_opportunity_no_batch(self):
        """Test batch detection with only 1-2 recent CIPs."""
        from datetime import datetime, timedelta
        
        three_days_ago = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Recent',
                        'last_updated': three_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    }
                ]
            }
        }
        
        is_batch = detect_batch_compression_opportunity(cips_info)
        
        # Only 1 CIP, not a batch
        self.assertFalse(is_batch)
    
    def test_detect_batch_compression_opportunity_with_batch(self):
        """Test batch detection with 3+ CIPs within 7 days."""
        from datetime import datetime, timedelta
        
        two_days_ago = (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')
        five_days_ago = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        six_days_ago = (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {'id': 'cip0001', 'title': 'CIP 1', 'last_updated': two_days_ago, 
                     'compressed': False, 'priority': 'high'},
                    {'id': 'cip0002', 'title': 'CIP 2', 'last_updated': five_days_ago,
                     'compressed': False, 'priority': 'high'},
                    {'id': 'cip0003', 'title': 'CIP 3', 'last_updated': six_days_ago,
                     'compressed': False, 'priority': 'high'}
                ]
            }
        }
        
        is_batch = detect_batch_compression_opportunity(cips_info)
        
        # 3 CIPs within 7 days, should be batch
        self.assertTrue(is_batch)
    
    def test_detect_batch_compression_opportunity_excludes_compressed(self):
        """Test that batch detection excludes already compressed CIPs."""
        from datetime import datetime, timedelta
        
        three_days_ago = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {'id': 'cip0001', 'title': 'Compressed', 'last_updated': three_days_ago,
                     'compressed': True, 'priority': 'high'},
                    {'id': 'cip0002', 'title': 'Uncompressed 1', 'last_updated': three_days_ago,
                     'compressed': False, 'priority': 'high'},
                    {'id': 'cip0003', 'title': 'Uncompressed 2', 'last_updated': three_days_ago,
                     'compressed': False, 'priority': 'high'}
                ]
            }
        }
        
        is_batch = detect_batch_compression_opportunity(cips_info)
        
        # Only 2 uncompressed CIPs, not a batch
        self.assertFalse(is_batch)
    
    def test_detect_batch_compression_opportunity_excludes_old(self):
        """Test that batch detection excludes CIPs older than 7 days."""
        from datetime import datetime, timedelta
        
        three_days_ago = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')
        ten_days_ago = (datetime.now() - timedelta(days=10)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {'id': 'cip0001', 'title': 'Recent 1', 'last_updated': three_days_ago,
                     'compressed': False, 'priority': 'high'},
                    {'id': 'cip0002', 'title': 'Recent 2', 'last_updated': three_days_ago,
                     'compressed': False, 'priority': 'high'},
                    {'id': 'cip0003', 'title': 'Old', 'last_updated': ten_days_ago,
                     'compressed': False, 'priority': 'high'}
                ]
            }
        }
        
        is_batch = detect_batch_compression_opportunity(cips_info)
        
        # Only 2 CIPs within 7 days, not a batch
        self.assertFalse(is_batch)
    
    def test_generate_compression_suggestions_no_candidates(self):
        """Test suggestion generation with no candidates."""
        cips_info = {'by_status': {'closed': []}}
        
        suggestions = generate_compression_suggestions(cips_info)
        
        self.assertEqual(len(suggestions), 0)
    
    def test_generate_compression_suggestions_single_cip(self):
        """Test suggestion generation with single CIP."""
        from datetime import datetime, timedelta
        
        five_days_ago = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0012',
                        'title': 'Test CIP',
                        'last_updated': five_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    }
                ]
            }
        }
        
        suggestions = generate_compression_suggestions(cips_info)
        
        self.assertGreater(len(suggestions), 0)
        # Should mention the CIP
        suggestions_text = ' '.join(suggestions)
        self.assertIn('CIP-cip0012', suggestions_text)
        self.assertIn('5 days ago', suggestions_text)
        self.assertIn('High priority', suggestions_text)
    
    def test_generate_compression_suggestions_multiple_cips(self):
        """Test suggestion generation with multiple CIPs."""
        from datetime import datetime, timedelta
        
        two_days_ago = (datetime.now() - timedelta(days=2)).strftime('%Y-%m-%d')
        five_days_ago = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'CIP 1',
                        'last_updated': five_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    },
                    {
                        'id': 'cip0002',
                        'title': 'CIP 2',
                        'last_updated': two_days_ago,
                        'compressed': False,
                        'priority': 'medium'
                    }
                ]
            }
        }
        
        suggestions = generate_compression_suggestions(cips_info)
        
        self.assertGreater(len(suggestions), 0)
        suggestions_text = ' '.join(suggestions)
        # Should mention both CIPs
        self.assertIn('CIP-cip0001', suggestions_text)
        self.assertIn('CIP-cip0002', suggestions_text)
        # Should show count
        self.assertIn('2', suggestions_text)
        # Should reference template
        self.assertIn('compression_checklist.md', suggestions_text)
    
    def test_generate_compression_suggestions_batch_opportunity(self):
        """Test suggestion generation with batch opportunity."""
        from datetime import datetime, timedelta
        
        three_days_ago = (datetime.now() - timedelta(days=3)).strftime('%Y-%m-%d')
        
        cips_info = {
            'by_status': {
                'closed': [
                    {'id': f'cip000{i}', 'title': f'CIP {i}', 'last_updated': three_days_ago,
                     'compressed': False, 'priority': 'high'}
                    for i in range(1, 5)  # 4 CIPs
                ]
            }
        }
        
        suggestions = generate_compression_suggestions(cips_info)
        
        self.assertGreater(len(suggestions), 0)
        suggestions_text = ' '.join(suggestions)
        # Should mention batch opportunity
        self.assertIn('Batch compression opportunity', suggestions_text)
    
    def test_generate_next_steps_includes_compression(self):
        """Test that compression suggestions appear in next steps."""
        from datetime import datetime, timedelta
        
        five_days_ago = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        
        git_info = {}
        cips_info = {
            'by_status': {
                'proposed': [],
                'accepted': [],
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Uncompressed CIP',
                        'last_updated': five_days_ago,
                        'compressed': False,
                        'priority': 'high'
                    }
                ]
            }
        }
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info)
        
        # Should include compression suggestion
        next_steps_text = ' '.join(next_steps)
        self.assertIn('Compress', next_steps_text)
        self.assertIn('CIP-cip0001', next_steps_text)
    
    def test_generate_next_steps_no_compression_when_all_compressed(self):
        """Test that no compression suggestions when all CIPs compressed."""
        from datetime import datetime, timedelta
        
        five_days_ago = (datetime.now() - timedelta(days=5)).strftime('%Y-%m-%d')
        
        git_info = {}
        cips_info = {
            'by_status': {
                'proposed': [],
                'accepted': [],
                'closed': [
                    {
                        'id': 'cip0001',
                        'title': 'Compressed CIP',
                        'last_updated': five_days_ago,
                        'compressed': True,  # Already compressed
                        'priority': 'high'
                    }
                ]
            }
        }
        backlog_info = {'by_status': {'in_progress': [], 'proposed': []}, 
                       'by_priority': {'high': []}}
        requirements_info = {'has_framework': True}
        
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info)
        
        # Should NOT include compression suggestion
        next_steps_text = ' '.join(next_steps)
        # Avoid false positives from other mentions of "compress" in different contexts
        self.assertNotIn('CIP-cip0001', next_steps_text)


class TestDocumentationSpecIntegration(unittest.TestCase):
    """Test documentation specification integration (REQ-000F)."""
    
    def setUp(self):
        """Create temp directory for test files."""
        self.test_dir = tempfile.mkdtemp()
        self.original_dir = os.getcwd()
        os.chdir(self.test_dir)
        
        # Create .vibesafe directory
        os.makedirs('.vibesafe', exist_ok=True)
        
        # Create cip directory for CIP files
        os.makedirs('cip', exist_ok=True)
    
    def tearDown(self):
        """Clean up temp directory."""
        os.chdir(self.original_dir)
        shutil.rmtree(self.test_dir)
    
    def test_load_documentation_spec_valid(self):
        """Test loading valid documentation specification."""
        spec_content = """documentation:
  system: "sphinx"
  source_dir: "docs/source"
  targets:
    infrastructure: "docs/source/architecture.md"
    feature: "docs/source/features.md"
"""
        
        with open('.vibesafe/documentation.yml', 'w') as f:
            f.write(spec_content)
        
        spec = load_documentation_spec()
        self.assertIsNotNone(spec)
        self.assertEqual(spec['documentation']['system'], 'sphinx')
        self.assertEqual(spec['documentation']['targets']['infrastructure'], 'docs/source/architecture.md')
    
    def test_load_documentation_spec_missing(self):
        """Test graceful handling of missing specification."""
        spec = load_documentation_spec()
        self.assertIsNone(spec)
    
    def test_load_documentation_spec_invalid_yaml(self):
        """Test error handling for invalid YAML."""
        invalid_yaml = "invalid: yaml: syntax::"
        
        with open('.vibesafe/documentation.yml', 'w') as f:
            f.write(invalid_yaml)
        
        # Should return None and print error (but not crash)
        spec = load_documentation_spec()
        self.assertIsNone(spec)
    
    def test_load_documentation_spec_alternative_locations(self):
        """Test loading from alternative locations."""
        spec_content = """documentation:
  system: "mkdocs"
"""
        
        # Test .vibesafe/docs.yml
        with open('.vibesafe/docs.yml', 'w') as f:
            f.write(spec_content)
        
        spec = load_documentation_spec()
        self.assertIsNotNone(spec)
        self.assertEqual(spec['documentation']['system'], 'mkdocs')
    
    def test_detect_cip_type_from_tags(self):
        """Test CIP type detection from frontmatter tags."""
        # Create CIP file with infrastructure tag
        cip_content = """---
title: "Installation System"
tags: ["infrastructure", "deployment"]
---

# CIP-0001: Installation System
"""
        cip_path = 'cip/cip0001.md'
        with open(cip_path, 'w') as f:
            f.write(cip_content)
        
        cip_info = {'tags': ['infrastructure', 'deployment'], 'title': 'Installation System'}
        cip_type = detect_cip_type(cip_path, cip_info)
        
        self.assertEqual(cip_type, 'infrastructure')
    
    def test_detect_cip_type_from_title(self):
        """Test CIP type detection from title keywords."""
        cip_info = {'title': 'Implement Search Functionality', 'tags': []}
        cip_type = detect_cip_type('cip/cip0002.md', cip_info)
        
        self.assertEqual(cip_type, 'feature')
    
    def test_detect_cip_type_process(self):
        """Test detection of process CIPs."""
        cip_info = {'title': 'Documentation Compression Workflow', 'tags': []}
        cip_type = detect_cip_type('cip/cip0003.md', cip_info)
        
        self.assertEqual(cip_type, 'process')
    
    def test_detect_cip_type_fallback(self):
        """Test fallback to 'guides' when type unclear."""
        cip_info = {'title': 'Miscellaneous Updates', 'tags': []}
        cip_type = detect_cip_type('cip/cip0004.md', cip_info)
        
        self.assertEqual(cip_type, 'guides')
    
    def test_get_compression_target_with_spec(self):
        """Test target suggestion with specification present."""
        spec = {
            'documentation': {
                'targets': {
                    'infrastructure': 'docs/source/architecture.md',
                    'feature': 'docs/source/features.md',
                    'process': 'docs/source/workflow.md',
                }
            }
        }
        
        target = get_compression_target('infrastructure', spec)
        self.assertEqual(target, 'docs/source/architecture.md')
        
        target = get_compression_target('feature', spec)
        self.assertEqual(target, 'docs/source/features.md')
    
    def test_get_compression_target_without_spec(self):
        """Test target suggestion without specification (fallback)."""
        target = get_compression_target('infrastructure', None)
        self.assertIsNone(target)
    
    def test_get_compression_target_fallback_to_guides(self):
        """Test fallback to guides when specific target not found."""
        spec = {
            'documentation': {
                'targets': {
                    'infrastructure': 'docs/source/architecture.md',
                    'guides': 'docs/source/',
                }
            }
        }
        
        # Request feature target, but it doesn't exist - should fall back to guides
        target = get_compression_target('feature', spec)
        self.assertEqual(target, 'docs/source/')
    
    def test_compression_suggestions_grouped_by_target(self):
        """Test that compression suggestions group CIPs by target."""
        spec_content = """documentation:
  system: "sphinx"
  targets:
    infrastructure: "docs/source/architecture.md"
    process: "docs/source/workflow.md"
"""
        
        with open('.vibesafe/documentation.yml', 'w') as f:
            f.write(spec_content)
        
        # Create CIP files
        cip1_content = """---
title: "Installation Redesign"
tags: ["infrastructure"]
last_updated: "2026-01-01"
status: "closed"
priority: "high"
---
"""
        cip2_content = """---
title: "Workflow Enhancement"
tags: ["process"]
last_updated: "2026-01-02"
status: "closed"
priority: "medium"
---
"""
        
        with open('cip/cipcip0001.md', 'w') as f:
            f.write(cip1_content)
        with open('cip/cipcip0002.md', 'w') as f:
            f.write(cip2_content)
        
        # Create mock CIP info
        cips_info = {
            'by_status': {
                'closed': [
                    {'id': 'cip0001', 'title': 'Installation Redesign', 'compressed': False, 
                     'last_updated': '2026-01-01', 'priority': 'high', 'tags': ['infrastructure']},
                    {'id': 'cip0002', 'title': 'Workflow Enhancement', 'compressed': False, 
                     'last_updated': '2026-01-02', 'priority': 'medium', 'tags': ['process']},
                ]
            }
        }
        
        suggestions = generate_compression_suggestions(cips_info)
        suggestions_text = ' '.join(suggestions)
        
        # Should mention both targets (grouped by target)
        self.assertIn('architecture.md', suggestions_text)
        self.assertIn('workflow.md', suggestions_text)
        # Should group by CIP type
        self.assertIn('Infrastructure CIPs', suggestions_text)
        self.assertIn('Process CIPs', suggestions_text)
    
    def test_documentation_spec_prompts_no_spec(self):
        """Test prompts when no specification exists."""
        cips_info = {
            'by_status': {
                'closed': [
                    {'id': 'cip0001', 'title': 'Test CIP', 'compressed': False, 
                     'last_updated': '2026-01-01', 'priority': 'high'}
                ]
            }
        }
        
        prompts = generate_documentation_spec_prompts(cips_info)
        prompts_text = ' '.join(prompts)
        
        # Should suggest creating documentation.yml
        self.assertIn('documentation specification', prompts_text.lower())
        self.assertIn('.vibesafe/documentation.yml', prompts_text)
    
    def test_documentation_spec_prompts_spec_exists(self):
        """Test prompts when specification exists."""
        spec_content = """documentation:
  system: "sphinx"
  source_dir: "docs/source"
  targets:
    infrastructure: "docs/source/architecture.md"
"""
        
        with open('.vibesafe/documentation.yml', 'w') as f:
            f.write(spec_content)
        
        cips_info = {
            'by_status': {
                'closed': []  # No compression candidates
            }
        }
        
        prompts = generate_documentation_spec_prompts(cips_info)
        
        # Should not suggest creating spec if it exists and no compression needed
        self.assertEqual(len(prompts), 0)


class TestLocalHooks(unittest.TestCase):
    """Tests for CIP-0017: Local Function Hooks for whats-next.

    All tests use tmp_path-style temporary directories (via tempfile.TemporaryDirectory)
    to create transient local modules so they are fully self-contained.
    """

    # ------------------------------------------------------------------
    # _load_local_module() tests
    # ------------------------------------------------------------------

    def test_load_local_module_missing_file_returns_none(self):
        """Returns None silently when the file does not exist."""
        with tempfile.TemporaryDirectory() as td:
            result = _load_local_module(os.path.join(td, "nonexistent.py"))
        self.assertIsNone(result)

    def test_load_local_module_valid_file_returns_module(self):
        """Returns the loaded module when the file is valid Python."""
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "hook.py")
            with open(p, "w") as f:
                f.write("MARKER = 42\n")
            mod = _load_local_module(p)
        self.assertIsNotNone(mod)
        self.assertEqual(mod.MARKER, 42)

    def test_load_local_module_has_expected_attributes(self):
        """Loaded module exposes functions defined in the stub."""
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "hook.py")
            with open(p, "w") as f:
                f.write(
                    "def get_local_next_steps(ctx): return []\n"
                    "def get_local_sections(ctx): return []\n"
                )
            mod = _load_local_module(p)
        self.assertTrue(hasattr(mod, "get_local_next_steps"))
        self.assertTrue(hasattr(mod, "get_local_sections"))

    def test_load_local_module_syntax_error_returns_none_and_warns(self):
        """Prints a warning and returns None when the file has a syntax error."""
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "hook.py")
            with open(p, "w") as f:
                f.write("def broken(: pass\n")
            with patch("builtins.print") as mock_print:
                mod = _load_local_module(p)
        self.assertIsNone(mod)
        printed = " ".join(str(c) for call in mock_print.call_args_list for c in call[0])
        self.assertIn("Warning", printed)

    def test_load_local_module_runtime_error_returns_none_and_warns(self):
        """Prints a warning and returns None when the module raises on import."""
        with tempfile.TemporaryDirectory() as td:
            p = os.path.join(td, "hook.py")
            with open(p, "w") as f:
                f.write("raise RuntimeError('boom')\n")
            with patch("builtins.print") as mock_print:
                mod = _load_local_module(p)
        self.assertIsNone(mod)
        printed = " ".join(str(c) for call in mock_print.call_args_list for c in call[0])
        self.assertIn("Warning", printed)

    # ------------------------------------------------------------------
    # generate_next_steps() + get_local_next_steps() integration tests
    # ------------------------------------------------------------------

    def _minimal_infos(self):
        """Return minimal scan-result dicts that satisfy generate_next_steps()."""
        return (
            {},  # git_info
            {"total": 0, "with_frontmatter": 0, "without_frontmatter": [],
             "by_status": {"proposed": [], "accepted": [], "implemented": [], "closed": []}},
            {"total": 0, "with_frontmatter": 0, "without_frontmatter": [],
             "by_priority": {"high": [], "medium": [], "low": []},
             "by_status": {"proposed": [], "ready": [], "in_progress": [],
                           "completed": [], "abandoned": [], "superseded": []}},
            {"has_framework": False},  # requirements_info
        )

    def _make_hook(self, code: str):
        """Write code to a temp file, load it, and return (module, tmpdir)."""
        td = tempfile.mkdtemp()
        p = os.path.join(td, "hook.py")
        with open(p, "w") as f:
            f.write(code)
        mod = _load_local_module(p)
        return mod, td

    def test_local_next_steps_plain_string_appended(self):
        """Plain string items are appended after VibeSafe suggestions."""
        mod, td = self._make_hook(
            "def get_local_next_steps(ctx): return ['extra step']\n"
        )
        git, cips, backlog, reqs = self._minimal_infos()
        steps = generate_next_steps(git, cips, backlog, reqs, local_mod=mod, context={})
        self.assertIn("extra step", steps)
        self.assertEqual(steps[-1], "extra step")
        shutil.rmtree(td)

    def test_local_next_steps_high_prepended(self):
        """("high", …) items are prepended before all VibeSafe suggestions."""
        mod, td = self._make_hook(
            "def get_local_next_steps(ctx): return [('high', 'URGENT ITEM')]\n"
        )
        git, cips, backlog, reqs = self._minimal_infos()
        steps = generate_next_steps(git, cips, backlog, reqs, local_mod=mod, context={})
        self.assertIn("URGENT ITEM", steps)
        self.assertEqual(steps[0], "URGENT ITEM")
        shutil.rmtree(td)

    def test_local_next_steps_low_appended(self):
        """("low", …) items are appended after all VibeSafe suggestions."""
        mod, td = self._make_hook(
            "def get_local_next_steps(ctx): return [('low', 'low priority')]\n"
        )
        git, cips, backlog, reqs = self._minimal_infos()
        steps = generate_next_steps(git, cips, backlog, reqs, local_mod=mod, context={})
        self.assertIn("low priority", steps)
        self.assertEqual(steps[-1], "low priority")
        shutil.rmtree(td)

    def test_local_next_steps_mixed_ordering(self):
        """Mixed list: high items first, low/plain items last."""
        mod, td = self._make_hook(
            "def get_local_next_steps(ctx):\n"
            "    return [('high', 'H1'), 'P1', ('low', 'L1')]\n"
        )
        git, cips, backlog, reqs = self._minimal_infos()
        steps = generate_next_steps(git, cips, backlog, reqs, local_mod=mod, context={})
        self.assertEqual(steps[0], "H1")
        self.assertIn("P1", steps)
        self.assertIn("L1", steps)
        vibesafe_end = steps.index("P1") if "P1" in steps else -1
        self.assertGreater(steps.index("P1"), 0)
        self.assertGreater(steps.index("L1"), steps.index("P1"))
        shutil.rmtree(td)

    def test_local_next_steps_exception_caught_and_warned(self):
        """Exception inside get_local_next_steps is caught; output unaffected."""
        mod, td = self._make_hook(
            "def get_local_next_steps(ctx): raise ValueError('hook error')\n"
        )
        git, cips, backlog, reqs = self._minimal_infos()
        with patch("builtins.print") as mock_print:
            steps = generate_next_steps(git, cips, backlog, reqs, local_mod=mod, context={})
        printed = " ".join(str(c) for call in mock_print.call_args_list for c in call[0])
        self.assertIn("Warning", printed)
        self.assertIsInstance(steps, list)
        shutil.rmtree(td)

    def test_local_next_steps_missing_function_no_error(self):
        """No error when module lacks get_local_next_steps."""
        mod, td = self._make_hook("MARKER = 1\n")
        git, cips, backlog, reqs = self._minimal_infos()
        steps = generate_next_steps(git, cips, backlog, reqs, local_mod=mod, context={})
        self.assertIsInstance(steps, list)
        shutil.rmtree(td)

    def test_no_local_module_unchanged_behaviour(self):
        """When local_mod is None, generate_next_steps() behaves as before."""
        git, cips, backlog, reqs = self._minimal_infos()
        steps_without = generate_next_steps(git, cips, backlog, reqs)
        steps_with_none = generate_next_steps(git, cips, backlog, reqs, local_mod=None, context={})
        self.assertEqual(steps_without, steps_with_none)

    # ------------------------------------------------------------------
    # _render_local_sections() + get_local_sections() integration tests
    # ------------------------------------------------------------------

    def _capture_render(self, mod, context, position):
        """Run _render_local_sections and return all printed lines as a list."""
        printed = []
        with patch("builtins.print", side_effect=lambda *a, **kw: printed.append(" ".join(str(x) for x in a))):
            _render_local_sections(mod, context, position)
        return printed

    def test_sections_2tuple_rendered_in_after_pass(self):
        """2-tuple (title, lines) defaults to "after" position."""
        mod, td = self._make_hook(
            "def get_local_sections(ctx):\n"
            "    return [('My Section', ['  line1', '  line2'])]\n"
        )
        out = self._capture_render(mod, {"position": "after"}, "after")
        full = "\n".join(out)
        self.assertIn("My Section", full)
        self.assertIn("line1", full)
        shutil.rmtree(td)

    def test_sections_2tuple_not_rendered_in_before_pass(self):
        """2-tuple defaults to "after" so it should NOT appear in "before" pass."""
        mod, td = self._make_hook(
            "def get_local_sections(ctx):\n"
            "    return [('After Only', ['  content'])]\n"
        )
        out = self._capture_render(mod, {"position": "before"}, "before")
        full = "\n".join(out)
        self.assertNotIn("After Only", full)
        shutil.rmtree(td)

    def test_sections_3tuple_before_rendered_in_before_pass(self):
        """3-tuple with position="before" appears in the "before" pass."""
        mod, td = self._make_hook(
            "def get_local_sections(ctx):\n"
            "    return [('BLOCKER', ['  fix me'], 'before')]\n"
        )
        out = self._capture_render(mod, {"position": "before"}, "before")
        full = "\n".join(out)
        self.assertIn("BLOCKER", full)
        shutil.rmtree(td)

    def test_sections_3tuple_before_not_rendered_in_after_pass(self):
        """3-tuple with position="before" does NOT appear in the "after" pass."""
        mod, td = self._make_hook(
            "def get_local_sections(ctx):\n"
            "    return [('BLOCKER', ['  fix me'], 'before')]\n"
        )
        out = self._capture_render(mod, {"position": "after"}, "after")
        full = "\n".join(out)
        self.assertNotIn("BLOCKER", full)
        shutil.rmtree(td)

    def test_sections_3tuple_after_rendered_in_after_pass(self):
        """3-tuple with position="after" appears in the "after" pass."""
        mod, td = self._make_hook(
            "def get_local_sections(ctx):\n"
            "    return [('EXTRAS', ['  extra info'], 'after')]\n"
        )
        out = self._capture_render(mod, {"position": "after"}, "after")
        full = "\n".join(out)
        self.assertIn("EXTRAS", full)
        shutil.rmtree(td)

    def test_sections_exception_caught_and_warned(self):
        """Exception inside get_local_sections is caught; warning printed."""
        mod, td = self._make_hook(
            "def get_local_sections(ctx): raise RuntimeError('oops')\n"
        )
        printed = []
        with patch("builtins.print", side_effect=lambda *a, **kw: printed.append(" ".join(str(x) for x in a))):
            _render_local_sections(mod, {"position": "after"}, "after")
        full = "\n".join(printed)
        self.assertIn("Warning", full)
        shutil.rmtree(td)

    def test_sections_missing_function_no_error(self):
        """No error when module lacks get_local_sections."""
        mod, td = self._make_hook("MARKER = 1\n")
        out = self._capture_render(mod, {"position": "after"}, "after")
        self.assertEqual(out, [])
        shutil.rmtree(td)

    def test_no_local_mod_render_is_noop(self):
        """_render_local_sections with local_mod=None prints nothing."""
        out = self._capture_render(None, {"position": "after"}, "after")
        self.assertEqual(out, [])

    def test_context_position_key_passed_to_hook(self):
        """The 'position' key in the context forwarded to get_local_sections."""
        received = []
        mod, td = self._make_hook(
            "def get_local_sections(ctx):\n"
            "    import builtins; builtins._test_pos = ctx.get('position')\n"
            "    return []\n"
        )
        import builtins as _builtins
        _render_local_sections(mod, {}, "before")
        self.assertEqual(getattr(_builtins, "_test_pos", None), "before")
        shutil.rmtree(td)


class TestScanCoes(unittest.TestCase):
    """Tests for scan_coes() — CoE directory scanning (CIP-0016)."""

    def _write(self, path: str, content: str) -> None:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(content)

    def _coe(self, td: str, name: str, status: str, cls: int = 0) -> str:
        content = f"""---
id: "{name}"
title: "Test CoE {name}"
class: {cls}
owner: "Test Owner"
status: "{status}"
created: "2026-07-16"
last_updated: "2026-07-16"
incident_date: "2026-07-16"
spawned_cips: []
spawned_backlog: []
spawned_requirements: []
---
# CoE: Test
"""
        path = os.path.join(td, "coe", f"{name}.md")
        self._write(path, content)
        return path

    def test_returns_empty_when_no_coe_dir(self):
        td = tempfile.mkdtemp()
        try:
            orig = os.getcwd()
            os.chdir(td)
            result = scan_coes()
            self.assertEqual(result, {})
        finally:
            os.chdir(orig)
            shutil.rmtree(td)

    def test_skips_readme_and_template(self):
        td = tempfile.mkdtemp()
        try:
            orig = os.getcwd()
            os.chdir(td)
            os.makedirs(os.path.join(td, "coe"))
            self._write(os.path.join(td, "coe", "README.md"), "# readme")
            self._write(os.path.join(td, "coe", "coe_template.md"), "# template")
            result = scan_coes()
            self.assertEqual(result["total"], 0)
        finally:
            os.chdir(orig)
            shutil.rmtree(td)

    def test_open_coe_appears_in_open(self):
        td = tempfile.mkdtemp()
        try:
            orig = os.getcwd()
            os.chdir(td)
            self._coe(td, "2026-07-16_test-incident", "Open", cls=1)
            result = scan_coes()
            self.assertEqual(result["total"], 1)
            self.assertEqual(len(result["by_status"]["open"]), 1)
            self.assertEqual(result["by_status"]["open"][0]["class"], 1)
        finally:
            os.chdir(orig)
            shutil.rmtree(td)

    def test_analysed_coe_appears_in_analysed(self):
        td = tempfile.mkdtemp()
        try:
            orig = os.getcwd()
            os.chdir(td)
            self._coe(td, "2026-07-16_analysed", "Analysed")
            result = scan_coes()
            self.assertEqual(len(result["by_status"]["analysed"]), 1)
            self.assertEqual(len(result["by_status"]["open"]), 0)
        finally:
            os.chdir(orig)
            shutil.rmtree(td)

    def test_closed_coe_appears_in_closed(self):
        td = tempfile.mkdtemp()
        try:
            orig = os.getcwd()
            os.chdir(td)
            self._coe(td, "2026-07-16_closed", "Closed")
            result = scan_coes()
            self.assertEqual(len(result["by_status"]["closed"]), 1)
            self.assertEqual(len(result["by_status"]["open"]), 0)
        finally:
            os.chdir(orig)
            shutil.rmtree(td)

    def test_no_frontmatter_tracked(self):
        td = tempfile.mkdtemp()
        try:
            orig = os.getcwd()
            os.chdir(td)
            path = os.path.join(td, "coe", "2026-07-16_bare.md")
            self._write(path, "# No frontmatter here\n")
            result = scan_coes()
            self.assertEqual(result["total"], 1)
            self.assertEqual(len(result["without_frontmatter"]), 1)
            self.assertEqual(len(result["by_status"]["open"]), 0)
        finally:
            os.chdir(orig)
            shutil.rmtree(td)


# --- CIP-001C Phase 3: branch display and next steps ---------------------------

def _cip_md(cid, status, branch=None):
    branch_line = f'branch: "{branch}"\n' if branch else ""
    return (
        f'---\nid: "{cid}"\ntitle: "T{cid}"\nstatus: "{status}"\n{branch_line}'
        f'created: "2026-12-23"\nlast_updated: "2026-12-23"\nauthor: "A"\n---\n\n# CIP-{cid}: T{cid}\n'
    )


def _git(root, *args):
    import subprocess
    subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True)


def _git_repo(root):
    _git(root, "init", "-q", "-b", "main")
    _git(root, "config", "user.name", "Test Human")
    _git(root, "config", "user.email", "test@example.invalid")
    _git(root, "config", "commit.gpgsign", "false")


def _commit(root, message):
    _git(root, "add", "-A")
    _git(root, "commit", "-q", "--no-verify", "-m", message)


def _write_cip(root, cid, status, branch=None):
    (root / "cip").mkdir(exist_ok=True)
    (root / "cip" / f"cip{cid}.md").write_text(_cip_md(cid, status, branch), encoding="utf-8")


def _empty_buckets(**overrides):
    buckets = {s: [] for s in ('proposed', 'accepted', 'in_progress', 'implemented', 'closed', 'rejected', 'deferred')}
    buckets.update(overrides)
    return buckets


def test_scan_cips_records_declared_branch(tmp_path, monkeypatch):
    _write_cip(tmp_path, "0001", "Accepted", "cip0001-work")
    _write_cip(tmp_path, "0002", "In Progress")
    monkeypatch.chdir(tmp_path)
    info = scan_cips()
    assert info["by_status"]["accepted"][0]["branch"] == "cip0001-work"
    assert "branch" not in info["by_status"]["in_progress"][0]


def test_detect_default_branch_prefers_origin_head(tmp_path, monkeypatch):
    from scripts.whats_next import detect_default_branch  # pyright: ignore[reportMissingImports]
    _git_repo(tmp_path)
    _write_cip(tmp_path, "0001", "Proposed")
    _commit(tmp_path, "init")
    _git(tmp_path, "update-ref", "refs/remotes/origin/trunk", "HEAD")
    _git(tmp_path, "symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
    monkeypatch.chdir(tmp_path)
    assert detect_default_branch() == "trunk"


def test_detect_default_branch_falls_back_to_local_main_or_master(tmp_path, monkeypatch):
    from scripts.whats_next import detect_default_branch  # pyright: ignore[reportMissingImports]
    _git_repo(tmp_path)
    _write_cip(tmp_path, "0001", "Proposed")
    _commit(tmp_path, "init")
    monkeypatch.chdir(tmp_path)
    assert detect_default_branch() == "main"
    _git(tmp_path, "branch", "-m", "main", "master")
    assert detect_default_branch() == "master"


def test_detect_default_branch_outside_git_is_main(tmp_path, monkeypatch):
    from scripts.whats_next import detect_default_branch  # pyright: ignore[reportMissingImports]
    monkeypatch.chdir(tmp_path)
    assert detect_default_branch() == "main"


def test_annotate_cip_branches_peeks_local_branch_and_worktree(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    repo = tmp_path / "repo"
    repo.mkdir()
    _git_repo(repo)
    _write_cip(repo, "0001", "Accepted", "cip0001-work")
    _write_cip(repo, "0002", "Accepted", "cip0002-absent")
    _commit(repo, "accept")
    _git(repo, "branch", "cip0001-work")
    worktree = tmp_path / "repo-cip0001"
    _git(repo, "worktree", "add", "-q", str(worktree), "cip0001-work")
    _write_cip(worktree, "0001", "In Progress", "cip0001-work")
    _commit(worktree, "start work")

    monkeypatch.chdir(repo)
    info = scan_cips()
    calls = []
    real_run = wn.run_command
    with mock.patch.object(wn, "run_command", side_effect=lambda cmd: calls.append(cmd) or real_run(cmd)):
        wn.annotate_cip_branches(info)

    assert not any("fetch" in c or "pull" in c for c in calls)
    assert info["branch_context"] == {"current": "main", "default": "main"}
    by_id = {c["id"]: c for c in info["by_status"]["accepted"]}
    work = by_id["cip0001"]
    assert work["branch_exists"] is True
    assert work["branch_status"] == "In Progress"
    assert os.path.realpath(work["worktree"]) == os.path.realpath(str(worktree))
    absent = by_id["cip0002"]
    assert absent["branch_exists"] is False
    assert "branch_status" not in absent and "worktree" not in absent


def test_annotate_cip_branches_outside_git_is_harmless(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    _write_cip(tmp_path, "0001", "Accepted", "cip0001-work")
    monkeypatch.chdir(tmp_path)
    info = scan_cips()
    wn.annotate_cip_branches(info)
    assert info["branch_context"]["current"] is None
    assert info["by_status"]["accepted"][0]["branch_exists"] is False


def _steps_for(cips_info):
    with mock.patch('scripts.whats_next.scan_coes', return_value={}):
        return generate_next_steps({}, cips_info, {'by_status': {}}, {'has_framework': True, 'has_template': True})


def test_next_steps_on_default_branch_point_to_work_branches():
    cips_info = {
        'branch_context': {'current': 'main', 'default': 'main'},
        'by_status': _empty_buckets(
            accepted=[{'id': 'cip0001', 'title': 'One', 'branch': 'cip0001-work', 'branch_exists': True,
                       'branch_status': 'In Progress', 'worktree': '/tmp/repo-cip0001'}],
            in_progress=[{'id': 'cip0002', 'title': 'Two', 'branch': 'cip0002-work', 'branch_exists': True}],
        ),
    }
    steps = _steps_for(cips_info)
    text = "\n".join(steps)
    assert "landmark" in text and "cip0001-work" in text and "cip0002-work" in text
    assert any("/tmp/repo-cip0001" in s and "cip0001" in s for s in steps)
    assert any("git switch cip0002-work" in s for s in steps)
    assert not any("Break down accepted CIP cip0001" in s for s in steps)


def test_next_steps_accepted_with_branch_breaks_down_on_that_branch():
    cips_info = {
        'branch_context': {'current': 'main', 'default': 'main'},
        'by_status': _empty_buckets(
            accepted=[{'id': 'cip0001', 'title': 'One', 'branch': 'cip0001-work', 'branch_exists': False}],
        ),
    }
    steps = _steps_for(cips_info)
    assert any("Break down accepted CIP cip0001" in s and "cip0001-work" in s for s in steps)
    assert any("cip0001-work" in s and "not found locally" in s for s in steps)


def test_next_steps_on_the_cip_branch_do_not_suggest_switching():
    cips_info = {
        'branch_context': {'current': 'cip0002-work', 'default': 'main'},
        'by_status': _empty_buckets(
            in_progress=[{'id': 'cip0002', 'title': 'Two', 'branch': 'cip0002-work', 'branch_exists': True}],
        ),
    }
    steps = _steps_for(cips_info)
    assert not any("git switch cip0002-work" in s for s in steps)
    assert not any("landmark" in s for s in steps)
    assert any("Continue implementing CIP cip0002" in s for s in steps)


def test_next_steps_without_branch_context_unchanged():
    cips_info = {'by_status': _empty_buckets(
        accepted=[{'id': 'cip0001', 'title': 'One', 'branch': 'cip0001-work'}],
    )}
    steps = _steps_for(cips_info)
    assert not any("git switch" in s or "landmark" in s for s in steps)
    assert any("Break down accepted CIP cip0001" in s for s in steps)


def test_main_displays_cip_branch():
    cips_info = {
        'total': 2, 'with_frontmatter': 2, 'without_frontmatter': [],
        'by_status': _empty_buckets(
            accepted=[{'id': 'cip0001', 'title': 'One', 'branch': 'cip0001-work', 'branch_exists': True,
                       'branch_status': 'In Progress', 'worktree': '/tmp/repo-cip0001'}],
            in_progress=[{'id': 'cip0002', 'title': 'Two', 'branch': 'cip0002-work'}],
        ),
    }
    with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
         mock.patch('scripts.whats_next.scan_cips', return_value=cips_info), \
         mock.patch('scripts.whats_next.scan_coes', return_value={}), \
         mock.patch('scripts.whats_next.run_update_scripts', return_value=[]), \
         mock.patch('scripts.whats_next.generate_next_steps', return_value=[]), \
         mock.patch('scripts.whats_next.scan_requirements', return_value={"has_framework": True}), \
         mock.patch('builtins.print') as mock_print:
        mock_args.return_value = mock.Mock(
            no_git=True, no_color=True, cip_only=True, backlog_only=False,
            requirements_only=False, tenets_only=False, quiet=False, compression_check=False,
            show_doc_spec=False, no_update=True, skip_validation=True,
        )
        from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
        main()

    printed = "\n".join(str(c.args[0]) for c in mock_print.call_args_list if c.args)
    assert re.search(r"cip0001: One .*branch: cip0001-work", printed)
    assert "In Progress on branch" in printed
    assert "worktree: /tmp/repo-cip0001" in printed
    assert re.search(r"cip0002: Two .*branch: cip0002-work", printed)


# --- CIP-001C Phase 5: unpushed CIP number-lock reminder ----------------------

def test_unpushed_new_cip_on_default_branch_notes_unlocked_number(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    _git_repo(tmp_path)
    _write_cip(tmp_path, "0001", "Closed")
    _commit(tmp_path, "initial")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    _write_cip(tmp_path, "001C", "Proposed")
    _commit(tmp_path, "propose 001C locally")

    monkeypatch.chdir(tmp_path)
    info = scan_cips()
    calls = []
    real_run = wn.run_command
    with mock.patch.object(wn, "run_command", side_effect=lambda cmd: calls.append(cmd) or real_run(cmd)):
        wn.annotate_cip_branches(info)

    assert not any("fetch" in c or "pull" in c for c in calls)
    steps = _steps_for(info)
    assert any("cip001C" in s and "not locked until pushed" in s for s in steps), steps


def test_unpushed_accepted_cip_on_default_branch_notes_unlocked(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    _git_repo(tmp_path)
    _write_cip(tmp_path, "001C", "Proposed")
    _commit(tmp_path, "proposed on remote")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    _write_cip(tmp_path, "001C", "Accepted", "cip001C-work")
    _commit(tmp_path, "accept locally")

    monkeypatch.chdir(tmp_path)
    info = scan_cips()
    wn.annotate_cip_branches(info)
    steps = _steps_for(info)
    assert any("cip001C" in s and "not locked until pushed" in s for s in steps), steps


def test_pushed_cips_do_not_emit_unlocked_note(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    _git_repo(tmp_path)
    _write_cip(tmp_path, "001C", "Proposed")
    _commit(tmp_path, "proposed")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")

    monkeypatch.chdir(tmp_path)
    info = scan_cips()
    wn.annotate_cip_branches(info)
    steps = _steps_for(info)
    assert not any("not locked until pushed" in s for s in steps), steps


def test_unpushed_commits_without_cip_changes_are_not_flagged(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    _git_repo(tmp_path)
    _write_cip(tmp_path, "0001", "Closed")
    _commit(tmp_path, "initial")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    (tmp_path / "README.md").write_text("local change\n", encoding="utf-8")
    _commit(tmp_path, "non-CIP change")
    monkeypatch.chdir(tmp_path)
    assert wn._unpushed_cip_locks("main") == []


def test_unpushed_changes_to_cip_system_files_are_not_flagged(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    _git_repo(tmp_path)
    _write_cip(tmp_path, "0001", "Closed")
    _commit(tmp_path, "initial")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    (tmp_path / "cip" / "README.md").write_text("# CIPs\n", encoding="utf-8")
    (tmp_path / "cip" / "cip_template.md").write_text(_cip_md("XXXX", "Proposed"), encoding="utf-8")
    _commit(tmp_path, "system files")
    monkeypatch.chdir(tmp_path)
    assert wn._unpushed_cip_locks("main") == []


def test_frontmatter_status_handles_missing_and_malformed_frontmatter():
    from scripts import whats_next as wn
    assert wn._frontmatter_status("# No frontmatter at all\n") is None
    assert wn._frontmatter_status("---\nstatus: [unclosed\n---\n") is None
    assert wn._frontmatter_status('---\nstatus: "Accepted"\n---\n') == "Accepted"


def test_scan_cips_regex_fallback_closed_and_no_status_section(tmp_path, monkeypatch):
    (tmp_path / "cip").mkdir()
    (tmp_path / "cip" / "cip0001.md").write_text(
        "# CIP-0001: Done\n\n## Status\n\n- [x] Proposed\n- [x] Accepted\n- [x] Closed\n", encoding="utf-8")
    (tmp_path / "cip" / "cip0002.md").write_text("# CIP-0002: No status section\n", encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    info = scan_cips()
    closed = info["by_status"]["closed"]
    assert [c["id"] for c in closed] == ["cip0001"]
    assert closed[0]["compressed"] is False
    assert not any(c["id"] == "cip0002" for bucket in info["by_status"].values() for c in bucket)


def test_main_annotates_cip_branches_unless_no_git():
    cips_info = {'total': 0, 'with_frontmatter': 0, 'without_frontmatter': [], 'by_status': _empty_buckets()}
    for no_git, expected_calls in ((False, 1), (True, 0)):
        with mock.patch('argparse.ArgumentParser.parse_args') as mock_args, \
             mock.patch('scripts.whats_next.get_git_status', return_value={}), \
             mock.patch('scripts.whats_next.scan_cips', return_value=cips_info), \
             mock.patch('scripts.whats_next.annotate_cip_branches') as mock_annotate, \
             mock.patch('scripts.whats_next.scan_coes', return_value={}), \
             mock.patch('scripts.whats_next.run_update_scripts', return_value=[]), \
             mock.patch('scripts.whats_next.generate_next_steps', return_value=[]), \
             mock.patch('scripts.whats_next.scan_requirements', return_value={"has_framework": True}), \
             mock.patch('builtins.print'):
            mock_args.return_value = mock.Mock(
                no_git=no_git, no_color=True, cip_only=True, backlog_only=False,
                requirements_only=False, tenets_only=False, quiet=False, compression_check=False,
                show_doc_spec=False, no_update=True, skip_validation=True,
            )
            from scripts.whats_next import main  # pyright: ignore[reportMissingImports]
            main()
        assert mock_annotate.call_count == expected_calls


def test_unlocked_note_visible_from_work_branch_too(tmp_path, monkeypatch):
    from scripts import whats_next as wn
    _git_repo(tmp_path)
    _write_cip(tmp_path, "0001", "Closed")
    _commit(tmp_path, "initial")
    _git(tmp_path, "update-ref", "refs/remotes/origin/main", "HEAD")
    _write_cip(tmp_path, "001C", "Accepted", "cip001C-work")
    _commit(tmp_path, "accept locally on main")
    _git(tmp_path, "checkout", "-q", "-b", "cip001C-work")

    monkeypatch.chdir(tmp_path)
    info = scan_cips()
    wn.annotate_cip_branches(info)
    steps = _steps_for(info)
    assert any("cip001C" in s and "not locked until pushed" in s for s in steps), steps


if __name__ == "__main__":
    unittest.main() 