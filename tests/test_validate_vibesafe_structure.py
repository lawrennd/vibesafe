#!/usr/bin/env python3
"""
Comprehensive tests for validate_vibesafe_structure.py

Tests validation logic, auto-fix functionality, and edge cases.
"""

import os
import sys
import tempfile
import shutil
import unittest
import io
from contextlib import redirect_stdout
from unittest import mock
from pathlib import Path
from typing import Optional

# Add repo root to path so we can import test_support
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

# Load canonical template module under the legacy import name.
from test_support import load_module_from_path

load_module_from_path(
    "scripts.validate_vibesafe_structure",
    Path(__file__).resolve().parents[1]
    / "templates"
    / "scripts"
    / "validate_vibesafe_structure.py",
)

from scripts.validate_vibesafe_structure import (  # pyright: ignore[reportMissingImports]
    extract_frontmatter,
    write_frontmatter,
    auto_fix_frontmatter,
    validate_file_naming,
    validate_yaml_frontmatter,
    validate_cross_references,
    check_system_file_drift,
    validate_human_attribution,
    check_governance_drift,
    check_cip_backlog_coverage,
    fix_reverse_links,
    normalize_github_id_list,
    normalize_github_refs,
    validate_github_refs,
    ValidationResult,
    COMPONENT_SPECS,
)


class TestValidationResult(unittest.TestCase):
    """Test ValidationResult class."""
    
    def test_initialization(self):
        result = ValidationResult()
        self.assertEqual(len(result.errors), 0)
        self.assertEqual(len(result.warnings), 0)
        self.assertEqual(len(result.info), 0)
        self.assertEqual(len(result.fixes), 0)
    
    def test_add_error(self):
        result = ValidationResult()
        result.add_error("Test error", "/path/to/file.md")
        self.assertEqual(len(result.errors), 1)
        self.assertTrue(result.has_errors())
    
    def test_add_warning(self):
        result = ValidationResult()
        result.add_warning("Test warning")
        self.assertEqual(len(result.warnings), 1)
        self.assertTrue(result.has_warnings())
    
    def test_add_fix(self):
        result = ValidationResult()
        result.add_fix("Fixed something", "/path/to/file.md")
        self.assertEqual(len(result.fixes), 1)
        self.assertTrue(result.has_fixes())


class TestFileNaming(unittest.TestCase):
    """Test file naming validation."""
    
    def test_requirement_naming_valid(self):
        result = ValidationResult()
        self.assertTrue(validate_file_naming('requirement', 'req0001_test.md', result))
        self.assertFalse(result.has_errors())
    
    def test_requirement_naming_invalid(self):
        result = ValidationResult()
        self.assertFalse(validate_file_naming('requirement', 'REQ-001_test.md', result))
        self.assertTrue(result.has_errors())
    
    def test_cip_naming_valid(self):
        result = ValidationResult()
        self.assertTrue(validate_file_naming('cip', 'cip0011.md', result))
        self.assertTrue(validate_file_naming('cip', 'cip0011_component-management.md', result))
        self.assertFalse(result.has_errors())
    
    def test_cip_naming_invalid(self):
        result = ValidationResult()
        self.assertFalse(validate_file_naming('cip', 'CIP-0011.md', result))
        self.assertTrue(result.has_errors())
    
    def test_backlog_naming_valid(self):
        result = ValidationResult()
        self.assertTrue(validate_file_naming('backlog', '2026-01-03_test-task.md', result))
        self.assertFalse(result.has_errors())
    
    def test_backlog_naming_invalid(self):
        result = ValidationResult()
        self.assertFalse(validate_file_naming('backlog', '01-03-2026_test-task.md', result))
        self.assertTrue(result.has_errors())
    
    def test_tenet_naming_valid(self):
        result = ValidationResult()
        self.assertTrue(validate_file_naming('tenet', 'simplicity-of-use.md', result))
        self.assertFalse(result.has_errors())


class TestFrontmatterExtraction(unittest.TestCase):
    """Test YAML frontmatter extraction."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_extract_valid_frontmatter(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001"
title: "Test"
status: "Proposed"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        self.assertIsNotNone(frontmatter)
        self.assertEqual(frontmatter['id'], '0001')
        self.assertEqual(frontmatter['title'], 'Test')
    
    def test_extract_missing_frontmatter(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = "# Test Content\n\nNo frontmatter here."
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        self.assertIsNone(frontmatter)
    
    def test_extract_invalid_yaml(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001
title: "Test
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        self.assertIsNone(frontmatter)


class TestAutoFix(unittest.TestCase):
    """Test auto-fix functionality."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_fix_status_capitalization(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001"
title: "Test"
status: "proposed"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        result = ValidationResult()
        
        # Test dry-run (should not modify file)
        auto_fix_frontmatter('requirement', test_file, frontmatter, result, dry_run=True)
        self.assertTrue(result.has_fixes())
        
        # Verify file wasn't modified
        new_frontmatter = extract_frontmatter(test_file)
        self.assertEqual(new_frontmatter['status'], 'proposed')
        
        # Test actual fix
        result2 = ValidationResult()
        auto_fix_frontmatter('requirement', test_file, frontmatter, result2, dry_run=False)
        self.assertTrue(result2.has_fixes())
        
        # Verify file was modified
        fixed_frontmatter = extract_frontmatter(test_file)
        self.assertEqual(fixed_frontmatter['status'], 'Proposed')
    
    def test_fix_priority_capitalization(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "2026-01-03_test"
title: "Test"
status: "Proposed"
priority: "high"
category: "features"
related_cips: []
owner: "Test Human"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        result = ValidationResult()
        
        auto_fix_frontmatter('backlog', test_file, frontmatter, result, dry_run=False)
        
        fixed_frontmatter = extract_frontmatter(test_file)
        self.assertEqual(fixed_frontmatter['priority'], 'High')
    
    def test_add_missing_last_updated(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001"
title: "Test"
status: "Proposed"
created: "2026-01-03"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        result = ValidationResult()
        
        auto_fix_frontmatter('requirement', test_file, frontmatter, result, dry_run=False)
        
        fixed_frontmatter = extract_frontmatter(test_file)
        self.assertIn('last_updated', fixed_frontmatter)
        self.assertEqual(fixed_frontmatter['last_updated'], '2026-01-03')
    
    def test_add_missing_category(self):
        test_file = os.path.join(self.temp_dir, 'features', 'test.md')
        os.makedirs(os.path.dirname(test_file), exist_ok=True)
        content = """---
id: "2026-01-03_test"
title: "Test"
status: "Proposed"
priority: "High"
created: "2026-01-03"
last_updated: "2026-01-03"
related_cips: []
owner: "Test Human"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        result = ValidationResult()
        
        auto_fix_frontmatter('backlog', test_file, frontmatter, result, dry_run=False)
        
        fixed_frontmatter = extract_frontmatter(test_file)
        self.assertEqual(fixed_frontmatter['category'], 'features')
    
    def test_add_missing_related_cips(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "2026-01-03_test"
title: "Test"
status: "Proposed"
priority: "High"
category: "features"
created: "2026-01-03"
last_updated: "2026-01-03"
owner: "Test Human"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        result = ValidationResult()
        
        auto_fix_frontmatter('backlog', test_file, frontmatter, result, dry_run=False)
        
        fixed_frontmatter = extract_frontmatter(test_file)
        self.assertIn('related_cips', fixed_frontmatter)
        self.assertEqual(fixed_frontmatter['related_cips'], [])
    
    def test_add_missing_related_tenets(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001"
title: "Test"
status: "Proposed"
priority: "High"
created: "2026-01-03"
last_updated: "2026-01-03"
stakeholders: ["test"]
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        frontmatter = extract_frontmatter(test_file)
        result = ValidationResult()
        
        auto_fix_frontmatter('requirement', test_file, frontmatter, result, dry_run=False)
        
        fixed_frontmatter = extract_frontmatter(test_file)
        self.assertIn('related_tenets', fixed_frontmatter)
        self.assertEqual(fixed_frontmatter['related_tenets'], [])


class TestYAMLValidation(unittest.TestCase):
    """Test YAML frontmatter validation."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_missing_required_field(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001"
title: "Test"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        result = ValidationResult()
        validate_yaml_frontmatter('requirement', test_file, result)
        
        self.assertTrue(result.has_errors())
        # Should have errors for missing required fields
        error_messages = [msg for msg, _ in result.errors]
        self.assertTrue(any('status' in msg for msg in error_messages))
    
    def test_invalid_status_value(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001"
title: "Test"
status: "InvalidStatus"
priority: "High"
created: "2026-01-03"
last_updated: "2026-01-03"
related_tenets: []
stakeholders: []
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        result = ValidationResult()
        validate_yaml_frontmatter('requirement', test_file, result)
        
        self.assertTrue(result.has_errors())
        error_messages = [msg for msg, _ in result.errors]
        self.assertTrue(any('Invalid status' in msg for msg in error_messages))
    
    def test_invalid_date_format(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "0001"
title: "Test"
status: "Proposed"
priority: "High"
created: "01/03/2026"
last_updated: "2026-01-03"
related_tenets: []
stakeholders: []
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        result = ValidationResult()
        validate_yaml_frontmatter('requirement', test_file, result)
        
        self.assertTrue(result.has_errors())
        error_messages = [msg for msg, _ in result.errors]
        self.assertTrue(any('Invalid date format' in msg for msg in error_messages))
    
    def test_backlog_related_requirements_requires_no_cip_reason(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "2026-01-03_test"
title: "Test"
status: "Proposed"
priority: "High"
category: "features"
created: "2026-01-03"
last_updated: "2026-01-03"
related_cips: []
owner: "Test Human"
related_requirements: ["0001"]
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)
        
        result = ValidationResult()
        validate_yaml_frontmatter('backlog', test_file, result)
        
        self.assertTrue(result.has_errors())
        error_messages = [msg for msg, _ in result.errors]
        self.assertTrue(any("no_cip_reason" in msg for msg in error_messages))

    def test_backlog_related_requirements_valid_exception(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "2026-01-03_test"
title: "Test"
status: "Proposed"
priority: "High"
category: "features"
created: "2026-01-03"
last_updated: "2026-01-03"
related_cips: []
owner: "Test Human"
related_requirements: ["0001"]
no_cip_reason: "Trivial bugfix: narrow change, no design decision needed"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)

        result = ValidationResult()
        validate_yaml_frontmatter('backlog', test_file, result)

        self.assertFalse(result.has_errors())

    def test_invalid_owner_multi_name(self):
        test_file = os.path.join(self.temp_dir, 'test.md')
        content = """---
id: "2026-01-03_test"
title: "Test"
status: "Proposed"
priority: "High"
category: "features"
created: "2026-01-03"
last_updated: "2026-01-03"
related_cips: []
owner: "Alice and Bob"
---

# Test Content
"""
        with open(test_file, 'w') as f:
            f.write(content)

        result = ValidationResult()
        validate_yaml_frontmatter('backlog', test_file, result)

        self.assertTrue(result.has_errors())
        error_messages = [msg for msg, _ in result.errors]
        self.assertTrue(any("single primary accountable human" in msg for msg in error_messages))


class TestCrossReferences(unittest.TestCase):
    """Test cross-reference validation."""
    
    def test_valid_cross_reference(self):
        all_ids = {
            'requirement': {'0001', '0002'},
            'cip': {'0011'},
            'backlog': set(),
            'tenet': {'simplicity-of-use'}
        }
        
        frontmatter = {
            'id': '0001',
            'related_tenets': ['simplicity-of-use']
        }
        
        result = ValidationResult()
        validate_cross_references('requirement', '/fake/path.md', frontmatter, all_ids, result)
        
        self.assertFalse(result.has_warnings())
    
    def test_broken_cross_reference(self):
        all_ids = {
            'requirement': {'0001'},
            'cip': set(),
            'backlog': set(),
            'tenet': set()
        }
        
        frontmatter = {
            'id': '0001',
            'related_tenets': ['nonexistent-tenet']
        }
        
        result = ValidationResult()
        validate_cross_references('requirement', '/fake/path.md', frontmatter, all_ids, result)
        
        self.assertTrue(result.has_warnings())
        warning_messages = [msg for msg, _ in result.warnings]
        self.assertTrue(any('Broken reference' in msg for msg in warning_messages))


class TestComponentSpecs(unittest.TestCase):
    """Test component specifications are correctly defined."""
    
    def test_all_components_defined(self):
        self.assertIn('requirement', COMPONENT_SPECS)
        self.assertIn('cip', COMPONENT_SPECS)
        self.assertIn('backlog', COMPONENT_SPECS)
        self.assertIn('tenet', COMPONENT_SPECS)
    
    def test_required_fields_present(self):
        for component_type, spec in COMPONENT_SPECS.items():
            self.assertIn('dir', spec)
            self.assertIn('pattern', spec)
            self.assertIn('required_fields', spec)
            self.assertIn('links_to', spec)
            self.assertIn('should_not_have', spec)
    
    def test_bottom_up_linking(self):
        # Requirements link to tenets
        self.assertIn('related_tenets', COMPONENT_SPECS['requirement']['links_to'])
        
        # CIPs link to requirements
        self.assertIn('related_requirements', COMPONENT_SPECS['cip']['links_to'])
        
        # Backlog links to CIPs
        self.assertIn('related_cips', COMPONENT_SPECS['backlog']['links_to'])
        
        # Tenets don't link upward (foundation)
        self.assertEqual(COMPONENT_SPECS['tenet']['links_to'], [])


class TestReverseLinkFix(unittest.TestCase):
    """Test reverse link fixing functionality."""
    
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        # Create component directories
        os.makedirs(os.path.join(self.temp_dir, 'requirements'))
        os.makedirs(os.path.join(self.temp_dir, 'cip'))
        os.makedirs(os.path.join(self.temp_dir, 'backlog', 'features'), exist_ok=True)
        os.makedirs(os.path.join(self.temp_dir, 'tenets'))
    
    def tearDown(self):
        shutil.rmtree(self.temp_dir)
    
    def test_fix_requirement_to_cip_reverse_link(self):
        """Test fixing requirement → CIP reverse link (should be CIP → requirement)."""
        # Create requirement with reverse link (related_cips - wrong direction)
        req_file = os.path.join(self.temp_dir, 'requirements', 'req0001_test.md')
        req_content = """---
id: "0001"
title: "Test Requirement"
status: "Proposed"
priority: "High"
created: "2026-01-03"
last_updated: "2026-01-03"
related_cips: ["0011"]
related_tenets: []
stakeholders: []
---

# Test Requirement
"""
        with open(req_file, 'w') as f:
            f.write(req_content)
        
        # Create CIP without link
        cip_file = os.path.join(self.temp_dir, 'cip', 'cip0011.md')
        cip_content = """---
id: "0011"
title: "Test CIP"
status: "Proposed"
created: "2026-01-03"
last_updated: "2026-01-03"
author: "Test Human"
---

# Test CIP
"""
        with open(cip_file, 'w') as f:
            f.write(cip_content)
        
        # Fix reverse links
        result = ValidationResult()
        fixes = fix_reverse_links(self.temp_dir, result, dry_run=False)
        
        # Verify fix was applied
        self.assertGreater(fixes, 0)
        
        # Check requirement no longer has related_cips
        req_fm = extract_frontmatter(req_file)
        self.assertNotIn('related_cips', req_fm)
        
        # Check CIP now has related_requirements
        cip_fm = extract_frontmatter(cip_file)
        self.assertIn('related_requirements', cip_fm)
        self.assertIn('0001', cip_fm['related_requirements'])
    
    def test_fix_tenet_to_requirement_reverse_link(self):
        """Test fixing tenet → requirement reverse link (should be requirement → tenet)."""
        # Create tenet with reverse link
        tenet_file = os.path.join(self.temp_dir, 'tenets', 'test-tenet.md')
        tenet_content = """---
id: "test-tenet"
title: "Test Tenet"
status: "Active"
created: "2026-01-03"
last_reviewed: "2026-01-03"
review_frequency: "Annual"
related_requirements: ["0001"]
---

# Test Tenet
"""
        with open(tenet_file, 'w') as f:
            f.write(tenet_content)
        
        # Create requirement without link
        req_file = os.path.join(self.temp_dir, 'requirements', 'req0001_test.md')
        req_content = """---
id: "0001"
title: "Test Requirement"
status: "Proposed"
priority: "High"
created: "2026-01-03"
last_updated: "2026-01-03"
related_tenets: []
stakeholders: []
---

# Test Requirement
"""
        with open(req_file, 'w') as f:
            f.write(req_content)
        
        result = ValidationResult()
        fixes = fix_reverse_links(self.temp_dir, result, dry_run=False)
        
        self.assertGreater(fixes, 0)
        
        # Check tenet no longer has related_requirements
        tenet_fm = extract_frontmatter(tenet_file)
        self.assertNotIn('related_requirements', tenet_fm)
        
        # Check requirement now has related_tenets
        req_fm = extract_frontmatter(req_file)
        self.assertIn('test-tenet', req_fm['related_tenets'])
    
    def test_dry_run_doesnt_modify_files(self):
        """Test that dry-run doesn't actually modify files."""
        req_file = os.path.join(self.temp_dir, 'requirements', 'req0001_test.md')
        req_content = """---
id: "0001"
title: "Test Requirement"
status: "Proposed"
priority: "High"
created: "2026-01-03"
last_updated: "2026-01-03"
related_cips: ["0011"]
related_tenets: []
stakeholders: []
---

# Test Requirement
"""
        with open(req_file, 'w') as f:
            f.write(req_content)
        
        cip_file = os.path.join(self.temp_dir, 'cip', 'cip0011.md')
        cip_content = """---
id: "0011"
title: "Test CIP"
status: "Proposed"
created: "2026-01-03"
last_updated: "2026-01-03"
author: "Test Human"
---

# Test CIP
"""
        with open(cip_file, 'w') as f:
            f.write(cip_content)
        
        result = ValidationResult()
        fix_reverse_links(self.temp_dir, result, dry_run=True)
        
        # Verify files weren't modified
        req_fm = extract_frontmatter(req_file)
        self.assertIn('related_cips', req_fm)
        
        cip_fm = extract_frontmatter(cip_file)
        self.assertNotIn('related_requirements', cip_fm)


class TestHumanAttribution(unittest.TestCase):
    """Tests for REQ-0010 attribution validation."""

    def test_rejects_non_string(self):
        result = ValidationResult()
        validate_human_attribution("cip", "cip/cip0001.md", "author", None, result)
        self.assertTrue(result.has_errors())

    def test_rejects_ai_and_placeholders(self):
        bad_values = [
            "AI",
            "assistant",
            "Unknown",
            "N/A",
            "[Author Name]",
            "Your Name Here",
            "OpenAI",
        ]
        for v in bad_values:
            result = ValidationResult()
            validate_human_attribution("cip", "cip/cip0001.md", "author", v, result)
            self.assertTrue(result.has_errors(), msg=f"Expected error for value: {v}")

    def test_rejects_multiple_owners(self):
        result = ValidationResult()
        validate_human_attribution("backlog", "backlog/features/x.md", "owner", "Alice, Bob", result)
        self.assertTrue(result.has_errors())

    def test_accepts_single_human_name(self):
        result = ValidationResult()
        validate_human_attribution("cip", "cip/cip0001.md", "author", "Neil Lawrence", result)
        self.assertFalse(result.has_errors())


class TestYamlFrontmatterValidationAdditional(unittest.TestCase):
    """Extra tests to cover value validation and backlog exception paths."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def _write(self, rel_path: str, content: str) -> str:
        path = os.path.join(self.temp_dir, rel_path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def test_autofix_backlog_capitalizes_and_adds_fields(self):
        backlog_file = self._write(
            "backlog/features/2026-01-01_test.md",
            """---
id: "2026-01-01_test"
title: "Test Task"
status: "ready"
priority: "high"
created: "2026-01-01"
owner: "Neil Lawrence"
---

# Task: Test Task
""",
        )

        result = ValidationResult()
        fm = validate_yaml_frontmatter("backlog", backlog_file, result, auto_fix=True, dry_run=False)

        # Should be fixed in-file, and re-read should reflect fixes.
        self.assertIsNotNone(fm)
        self.assertEqual(fm.get("status"), "Ready")
        self.assertEqual(fm.get("priority"), "High")
        self.assertEqual(fm.get("category"), "features")
        self.assertEqual(fm.get("related_cips"), [])
        self.assertEqual(fm.get("last_updated"), "2026-01-01")
        self.assertTrue(result.has_fixes())

    def test_invalid_status_priority_and_date_format(self):
        req_file = self._write(
            "requirements/req0001_test.md",
            """---
id: "0001"
title: "Test Requirement"
status: "BadStatus"
priority: "Urgent"
created: "20260101"
last_updated: "2026-01-01"
related_tenets: []
stakeholders: []
related_cips: ["0011"]
---

# Test Requirement
""",
        )

        result = ValidationResult()
        validate_yaml_frontmatter("requirement", req_file, result, auto_fix=False, dry_run=False)

        self.assertTrue(result.has_errors())
        errors = "\n".join(msg for msg, _p in result.errors)
        self.assertIn("Invalid status", errors)
        self.assertIn("Invalid priority", errors)
        self.assertIn("Invalid date format", errors)

        self.assertTrue(result.has_warnings())
        warnings = "\n".join(msg for msg, _p in result.warnings)
        self.assertIn("Violates bottom-up pattern", warnings)

    def test_backlog_related_requirements_exception_validation(self):
        backlog_file = self._write(
            "backlog/features/2026-01-02_test.md",
            """---
id: "2026-01-02_test"
title: "Test Task"
status: "Ready"
priority: "High"
created: "2026-01-02"
last_updated: "2026-01-02"
category: "features"
owner: "Neil Lawrence"
related_requirements: ["0001"]
related_cips: ["0011"]
---

# Task: Test Task
""",
        )

        result = ValidationResult()
        validate_yaml_frontmatter("backlog", backlog_file, result, auto_fix=False, dry_run=False)

        # related_requirements exception violated because related_cips is non-empty and no_cip_reason missing
        self.assertTrue(result.has_errors())
        errors = "\n".join(msg for msg, _p in result.errors)
        self.assertIn("Invalid exception", errors)

class TestGovernanceDriftWarnings(unittest.TestCase):
    """Tests for git-based governance drift warnings."""

    def test_warns_when_impl_changed_without_planning(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        # Simulate changes to implementation without CIP/backlog updates
        with unittest.mock.patch.object(
            v, "_get_git_changed_paths", return_value=["templates/scripts/whats_next.py"]
        ):
            check_governance_drift("/tmp", result)

        self.assertTrue(result.has_warnings())
        messages = [m for m, _p in result.warnings]
        self.assertTrue(any("Governance drift" in m for m in messages))

    def test_warns_when_requirements_and_impl_changed_without_planning(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        with unittest.mock.patch.object(
            v,
            "_get_git_changed_paths",
            return_value=["requirements/req0001_x.md", "templates/scripts/whats_next.py"],
        ):
            check_governance_drift("/tmp", result)

        messages = [m for m, _p in result.warnings]
        self.assertTrue(any("Traceability gap" in m for m in messages))

class TestSystemFileDrift(unittest.TestCase):
    """Tests for template/runtime drift detection (VibeSafe repo / dogfood installs)."""

    def _write(self, root: str, rel: str, content: str) -> str:
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def _touch(self, path: str, mtime: float) -> None:
        os.utime(path, (mtime, mtime))

    def _write_all_templates(self, root: str) -> None:
        # The drift check iterates a fixed set of pairs; create all template sources.
        self._write(root, "templates/scripts/whats_next.py", "# template whats-next\n")
        self._write(root, "templates/scripts/validate_vibesafe_structure.py", "# template validator\n")
        self._write(root, "templates/backlog/update_index.py", "# template backlog index\n")
        self._write(root, "templates/tenets/combine_tenets.py", "# template tenets combiner\n")

    def test_skips_when_no_templates_dir(self):
        """Downstream projects won't have templates/, so drift check should skip."""
        with tempfile.TemporaryDirectory() as tmp:
            result = ValidationResult()
            check_system_file_drift(tmp, result)
            self.assertFalse(result.has_errors())
            self.assertFalse(result.has_warnings())

    def test_no_error_when_templates_exist_but_runtime_missing(self):
        """Runtime copies may be absent; templates are canonical and should still validate."""
        with tempfile.TemporaryDirectory() as tmp:
            self._write_all_templates(tmp)

            result = ValidationResult()
            check_system_file_drift(tmp, result)
            self.assertFalse(result.has_errors())

    def test_runtime_ahead_of_templates_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            # Canonical template files
            self._write_all_templates(tmp)
            template_path = os.path.join(tmp, "templates/scripts/whats_next.py")
            self._write(tmp, "templates/scripts/whats_next.py", "print('template')\n")

            # Runtime copy exists + differs
            runtime_path = self._write(tmp, "scripts/whats_next.py", "print('runtime edited')\n")

            # Make runtime newer than template
            self._touch(template_path, 10.0)
            self._touch(runtime_path, 20.0)

            result = ValidationResult()
            check_system_file_drift(tmp, result)

            self.assertTrue(result.has_errors())
            combined = "\n".join(msg for msg, _path in result.errors)
            self.assertIn("runtime AHEAD of templates", combined)
            self.assertIn("scripts/whats_next.py", combined)

    def test_runtime_differs_but_not_ahead_is_flagged(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write_all_templates(tmp)
            template_path = os.path.join(tmp, "templates/scripts/whats_next.py")
            self._write(tmp, "templates/scripts/whats_next.py", "print('template')\n")

            runtime_path = self._write(tmp, "scripts/whats_next.py", "print('runtime stale')\n")

            # Make runtime older than template
            self._touch(template_path, 20.0)
            self._touch(runtime_path, 10.0)

            result = ValidationResult()
            check_system_file_drift(tmp, result)

            self.assertTrue(result.has_errors())
            combined = "\n".join(msg for msg, _path in result.errors)
            self.assertIn("runtime differs from templates", combined)

    def test_runtime_identical_to_template_is_ok(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write_all_templates(tmp)
            # Install an identical runtime copy
            self._write(tmp, "templates/scripts/whats_next.py", "print('same')\n")
            self._write(tmp, "scripts/whats_next.py", "print('same')\n")

            result = ValidationResult()
            check_system_file_drift(tmp, result)
            self.assertFalse(result.has_errors())

    def test_getmtime_failure_falls_back_to_generic_drift_error(self):
        """Covers the getmtime exception path (template/runtime drift still errors)."""
        with tempfile.TemporaryDirectory() as tmp:
            self._write_all_templates(tmp)
            self._write(tmp, "templates/scripts/whats_next.py", "print('template')\n")
            self._write(tmp, "scripts/whats_next.py", "print('runtime')\n")

            from scripts import validate_vibesafe_structure as v

            with mock.patch.object(v.os.path, "getmtime", side_effect=OSError("nope")):
                result = ValidationResult()
                check_system_file_drift(tmp, result)

            self.assertTrue(result.has_errors())
            combined = "\n".join(msg for msg, _path in result.errors)
            self.assertIn("runtime differs from templates", combined)

    def test_missing_template_is_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            # templates/ exists but required template file is missing
            os.makedirs(os.path.join(tmp, "templates", "scripts"), exist_ok=True)

            result = ValidationResult()
            check_system_file_drift(tmp, result)

            self.assertTrue(result.has_errors())
            combined = "\n".join(msg for msg, _path in result.errors)
            self.assertIn("Missing template system file", combined)

    def test_read_error_adds_warning(self):
        with tempfile.TemporaryDirectory() as tmp:
            self._write_all_templates(tmp)
            # runtime exists so drift check tries to read it
            runtime_path = self._write(tmp, "scripts/whats_next.py", "print('runtime')\n")

            from scripts import validate_vibesafe_structure as v

            real_open = open

            def open_side_effect(path, *args, **kwargs):
                if str(path).endswith("scripts/whats_next.py"):
                    raise OSError("boom")
                return real_open(path, *args, **kwargs)

            with mock.patch.object(v, "open", side_effect=open_side_effect):
                result = ValidationResult()
                check_system_file_drift(tmp, result)

            self.assertTrue(result.has_warnings())
            combined = "\n".join(msg for msg, _path in result.warnings)
            self.assertIn("Could not read system file drift pair", combined)

class TestGitChangedPaths(unittest.TestCase):
    """Unit tests for _get_git_changed_paths parsing logic."""

    def test_returns_none_when_not_git_repo(self):
        from scripts import validate_vibesafe_structure as v

        with mock.patch("subprocess.run") as m:
            m.return_value = mock.Mock(returncode=1, stdout="false\n")
            self.assertIsNone(v._get_git_changed_paths("/repo"))

    def test_returns_none_when_git_status_fails(self):
        from scripts import validate_vibesafe_structure as v

        with mock.patch("subprocess.run") as m:
            m.side_effect = [
                mock.Mock(returncode=0, stdout="true\n"),
                mock.Mock(returncode=2, stdout=""),
            ]
            self.assertIsNone(v._get_git_changed_paths("/repo"))

    def test_parses_renames_and_skips_blanks(self):
        from scripts import validate_vibesafe_structure as v

        with mock.patch("subprocess.run") as m:
            # First call: rev-parse
            m.side_effect = [
                mock.Mock(returncode=0, stdout="true\n"),
                mock.Mock(
                    returncode=0,
                    stdout="\n".join(
                        [
                            " M templates/scripts/whats_next.py",
                            "R  old/name.txt -> new/name.txt",
                            "?? untracked.file",
                            "  ",
                        ]
                    ),
                ),
            ]

            changed = v._get_git_changed_paths("/repo")

        self.assertEqual(
            changed,
            ["templates/scripts/whats_next.py", "new/name.txt", "untracked.file"],
        )


class TestGovernanceDriftMore(unittest.TestCase):
    def test_tenet_to_implementation_gap_warning(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        with mock.patch.object(
            v, "_get_git_changed_paths", return_value=["templates/scripts/x.py", "tenets/vibesafe/simplicity-of-use.md"]
        ):
            v.check_governance_drift("/repo", result)

        self.assertTrue(result.has_warnings())
        messages = "\n".join(m for m, _p in result.warnings)
        self.assertIn("Tenet→implementation gap", messages)


class TestValidatorHelpers(unittest.TestCase):
    def test_colored_wraps_text_and_resets(self):
        from scripts.validate_vibesafe_structure import Colors, colored  # pyright: ignore[reportMissingImports]

        Colors.BLUE = "<B>"
        Colors.END = "<E>"
        self.assertEqual(colored("x", Colors.BLUE), "<B>x<E>")

    def test_find_component_file_by_id_returns_none_when_dir_missing(self):
        from scripts import validate_vibesafe_structure as v

        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(v.find_component_file_by_id(tmp, "requirement", "0001"))

    def test_find_component_file_by_id_skips_non_md_and_missing_id(self):
        from scripts import validate_vibesafe_structure as v

        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "requirements"), exist_ok=True)
            with open(os.path.join(tmp, "requirements", "note.txt"), "w", encoding="utf-8") as f:
                f.write("nope")
            with open(os.path.join(tmp, "requirements", "req0001_test.md"), "w", encoding="utf-8") as f:
                f.write("---\nid: \"FFFF\"\n---\n")

            self.assertIsNone(v.find_component_file_by_id(tmp, "requirement", "0001"))

    def test_validate_component_skips_after_bad_filename(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        all_ids = {"requirement": set(), "cip": set(), "backlog": set(), "tenet": set()}
        with mock.patch.object(v, "validate_yaml_frontmatter") as m_yaml:
            v.validate_component(
                "/root",
                "requirement",
                "/root/requirements/not-a-req-file.md",  # doesn't match req pattern
                all_ids,
                result,
                auto_fix=False,
                dry_run=False,
            )
            m_yaml.assert_not_called()
        self.assertTrue(result.has_errors())

    def test_validate_yaml_frontmatter_handles_missing_frontmatter(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        with mock.patch.object(v, "extract_frontmatter", return_value=None):
            self.assertIsNone(v.validate_yaml_frontmatter("requirement", "requirements/req0001_test.md", result))
        self.assertTrue(result.has_errors())

    def test_validate_yaml_frontmatter_backlog_exception_type_errors(self):
        """Covers related_requirements type check, missing related_cips, and non-list related_cips."""
        from scripts import validate_vibesafe_structure as v

        backlog_file = "backlog/features/2026-01-03_test.md"

        result1 = ValidationResult()
        with mock.patch.object(
            v,
            "extract_frontmatter",
            return_value={
                "id": "2026-01-03_test",
                "title": "t",
                "status": "Ready",
                "priority": "High",
                "created": "2026-01-03",
                "last_updated": "2026-01-03",
                "owner": "Neil Lawrence",
                "category": "features",
                "related_requirements": "0001",  # wrong type
                # related_cips missing triggers error
            },
        ):
            v.validate_yaml_frontmatter("backlog", backlog_file, result1)
        self.assertTrue(result1.has_errors())
        errors1 = "\n".join(m for m, _p in result1.errors)
        self.assertIn("Invalid 'related_requirements'", errors1)
        self.assertIn("missing required field 'related_cips'", errors1)

        result2 = ValidationResult()
        with mock.patch.object(
            v,
            "extract_frontmatter",
            return_value={
                "id": "2026-01-03_test",
                "title": "t",
                "status": "Ready",
                "priority": "High",
                "created": "2026-01-03",
                "last_updated": "2026-01-03",
                "owner": "Neil Lawrence",
                "category": "features",
                "related_requirements": ["0001"],
                "related_cips": "cip0001",  # wrong type
                "no_cip_reason": "Because",
            },
        ):
            v.validate_yaml_frontmatter("backlog", backlog_file, result2)
        self.assertTrue(result2.has_errors())
        errors2 = "\n".join(m for m, _p in result2.errors)
        self.assertIn("Invalid 'related_cips': expected list", errors2)

    def test_validate_cross_references_coerces_scalar_to_list(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        all_ids = {"requirement": {"0001"}, "cip": set(), "backlog": set(), "tenet": set()}
        v.validate_cross_references(
            "requirement",
            "requirements/req0001_test.md",
            {"related_tenets": "user-autonomy"},
            all_ids,
            result,
        )
        self.assertTrue(result.has_warnings())


class TestFixReverseLinksWithMocks(unittest.TestCase):
    def test_fix_reverse_links_covers_missing_and_no_frontmatter_paths(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()

        def fake_find_component_files(_root, component_type):
            return {
                "tenet": ["tenets/t1.md", "tenets/t2.md"],
                "requirement": ["requirements/r1.md"],
                "cip": ["cip/c1.md"],
                "backlog": ["backlog/b1.md"],
            }[component_type]

        def fake_find_by_id(_root, component_type, target_id):
            mapping = {
                ("requirement", "0001"): "requirements/r1.md",
                ("requirement", "REQ_NO_FM"): "requirements/no.md",
                ("requirement", "MISSING_REQ"): None,
                ("cip", "CIP1"): "cip/c1.md",
                ("cip", "CIP_NO_FM"): "cip/no.md",
                ("cip", "MISSING_CIP"): None,
                ("backlog", "B1"): "backlog/b1.md",
                ("backlog", "MISSING_BACKLOG"): None,
            }
            return mapping.get((component_type, target_id))

        def fake_extract_frontmatter(path):
            fm = {
                "tenets/t1.md": {"id": "TENET1", "related_requirements": ["0001", "REQ_NO_FM", "MISSING_REQ"]},
                "tenets/t2.md": {"id": "TENET2"},  # triggers early continue
                "requirements/r1.md": {"id": "0001", "related_cips": ["CIP1", "CIP_NO_FM", "MISSING_CIP"]},
                "requirements/no.md": None,
                "cip/c1.md": {"id": "CIP1", "related_backlog": ["B1", "MISSING_BACKLOG"]},
                "cip/no.md": None,
                # Omit related_cips so the fixer adds an empty list.
                "backlog/b1.md": {"id": "B1", "related_requirements": ["0001"]},
            }
            return fm.get(path)

        with (
            mock.patch.object(v, "find_component_files", side_effect=fake_find_component_files),
            mock.patch.object(v, "find_component_file_by_id", side_effect=fake_find_by_id),
            mock.patch.object(v, "extract_frontmatter", side_effect=fake_extract_frontmatter),
            mock.patch.object(v, "write_frontmatter", return_value=True),
        ):
            fixes = v.fix_reverse_links("/root", result, dry_run=True)

        # Some fixes should have been applied, and several warnings emitted.
        self.assertGreaterEqual(fixes, 1)
        self.assertTrue(result.has_warnings())
        warnings = "\n".join(m for m, _p in result.warnings)
        self.assertIn("Cannot fix reverse link: requirement", warnings)
        self.assertIn("Cannot fix reverse link: CIP", warnings)
        self.assertIn("Cannot fix reverse link: backlog", warnings)


class TestFindFilesAndIdCollection(unittest.TestCase):
    def test_find_component_files_skips_templates_and_excluded_files(self):
        from scripts import validate_vibesafe_structure as v

        with tempfile.TemporaryDirectory() as tmp:
            # Create backlog directory plus a "templates" subdir (must be skipped).
            os.makedirs(os.path.join(tmp, "backlog", "features"), exist_ok=True)
            os.makedirs(os.path.join(tmp, "backlog", "features", "templates"), exist_ok=True)

            # Valid-looking task file.
            good = os.path.join(tmp, "backlog", "features", "2026-01-01_test.md")
            with open(good, "w", encoding="utf-8") as f:
                f.write("---\nid: \"2026-01-01_test\"\n---\n")

            # Excluded files.
            with open(os.path.join(tmp, "backlog", "features", "index.md"), "w", encoding="utf-8") as f:
                f.write("ignored")
            with open(os.path.join(tmp, "backlog", "features", "README.md"), "w", encoding="utf-8") as f:
                f.write("ignored")

            # Would match pattern but should be skipped because it's under a templates directory.
            bad = os.path.join(tmp, "backlog", "features", "templates", "2026-01-02_test.md")
            with open(bad, "w", encoding="utf-8") as f:
                f.write("---\nid: \"2026-01-02_test\"\n---\n")

            files = v.find_component_files(tmp, "backlog")
            self.assertIn(good, files)
            self.assertNotIn(bad, files)

    def test_collect_all_ids_picks_up_ids_when_present(self):
        from scripts import validate_vibesafe_structure as v

        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "requirements"), exist_ok=True)
            os.makedirs(os.path.join(tmp, "tenets", "vibesafe"), exist_ok=True)

            with open(os.path.join(tmp, "requirements", "req0001_test.md"), "w", encoding="utf-8") as f:
                f.write(
                    """---
id: "0001"
title: "Req"
status: "Ready"
priority: "High"
created: "2026-01-01"
last_updated: "2026-01-01"
related_tenets: []
stakeholders: []
---
"""
                )

            with open(os.path.join(tmp, "tenets", "vibesafe", "simplicity-of-use.md"), "w", encoding="utf-8") as f:
                f.write("---\nid: \"simplicity-of-use\"\n---\n")

            all_ids = v.collect_all_ids(tmp)
            self.assertIn("0001", all_ids["requirement"])
            self.assertIn("simplicity-of-use", all_ids["tenet"])


class TestWriteFrontmatterAndAutoFix(unittest.TestCase):
    def test_write_frontmatter_returns_false_on_exception(self):
        from scripts import validate_vibesafe_structure as v

        with mock.patch.object(v.frontmatter, "load", side_effect=Exception("boom")):
            self.assertFalse(v.write_frontmatter("x.md", {"id": "0001"}, dry_run=False))

    def test_auto_fix_frontmatter_none_returns_false(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        self.assertFalse(v.auto_fix_frontmatter("requirement", "requirements/req0001_test.md", None, result))


class TestPrintResultsAndMainCli(unittest.TestCase):
    def test_print_results_exercises_branches(self):
        from scripts import validate_vibesafe_structure as v

        result = ValidationResult()
        result.add_info("hello")
        result.add_fix("fixed thing", "file.md")
        result.add_warning("warn thing", "file.md")
        result.add_error("error thing", "file.md")

        buf = io.StringIO()
        with redirect_stdout(buf):
            v.print_results(result, strict=True, dry_run=True)

        out = buf.getvalue()
        self.assertIn("Validation FAILED", out)
        self.assertIn("DRY RUN", out)

    def test_main_exits_0_when_clean_and_skips_governance_when_requested(self):
        from scripts import validate_vibesafe_structure as v

        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.object(sys, "argv", ["prog", "--root", tmp, "--no-governance-drift"]),
                mock.patch.object(v, "collect_all_ids", return_value={"requirement": set(), "cip": set(), "backlog": set(), "tenet": set()}),
                mock.patch.object(v, "find_component_files", return_value=[]),
                mock.patch.object(v, "check_system_file_drift"),
                mock.patch.object(v, "check_governance_drift", side_effect=AssertionError("should not run")),
                mock.patch.object(v, "print_results"),
            ):
                with self.assertRaises(SystemExit) as se:
                    v.main()
                self.assertEqual(se.exception.code, 0)

    def test_main_strict_exits_1_on_warning(self):
        from scripts import validate_vibesafe_structure as v

        def add_warning(_root, _ctype, _file, _all_ids, result, *_a, **_k):
            result.add_warning("w", _file)

        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.object(sys, "argv", ["prog", "--root", tmp, "--strict", "--component", "req", "--no-governance-drift"]),
                mock.patch.object(v, "collect_all_ids", return_value={"requirement": set(), "cip": set(), "backlog": set(), "tenet": set()}),
                mock.patch.object(v, "find_component_files", return_value=["requirements/req0001_test.md"]),
                mock.patch.object(v, "validate_component", side_effect=add_warning),
                mock.patch.object(v, "check_system_file_drift"),
                mock.patch.object(v, "print_results"),
            ):
                with self.assertRaises(SystemExit) as se:
                    v.main()
                self.assertEqual(se.exception.code, 1)

    def test_main_no_color_calls_disable_and_fix_links_calls_fixer(self):
        from scripts import validate_vibesafe_structure as v

        with tempfile.TemporaryDirectory() as tmp:
            with (
                mock.patch.object(sys, "argv", ["prog", "--root", tmp, "--no-color", "--fix-links", "--no-governance-drift"]),
                mock.patch.object(v.Colors, "disable") as m_disable,
                mock.patch.object(v, "fix_reverse_links", return_value=2) as m_fix,
                mock.patch.object(v, "collect_all_ids", return_value={"requirement": set(), "cip": set(), "backlog": set(), "tenet": set()}),
                mock.patch.object(v, "find_component_files", return_value=[]),
                mock.patch.object(v, "check_system_file_drift"),
                mock.patch.object(v, "print_results"),
            ):
                with self.assertRaises(SystemExit):
                    v.main()

        m_disable.assert_called_once()
        m_fix.assert_called_once()


class TestColors(unittest.TestCase):
    def test_disable_clears_codes(self):
        from scripts.validate_vibesafe_structure import Colors  # pyright: ignore[reportMissingImports]

        Colors.disable()
        self.assertEqual(Colors.GREEN, "")
        self.assertEqual(Colors.END, "")


class TestCipBacklogCoverage(unittest.TestCase):
    """Tests for check_cip_backlog_coverage() (CIP-0019)."""

    def _write(self, root: str, rel: str, content: str) -> str:
        path = os.path.join(root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
        return path

    def _cip(self, root: str, cip_id: str, status: str, title: str = "Test CIP") -> str:
        content = f"""---
id: "{cip_id}"
title: "{title}"
status: "{status}"
author: "Test"
created: "2026-01-01"
last_updated: "2026-01-01"
---
# CIP-{cip_id}: {title}
"""
        return self._write(root, f"cip/cip{cip_id}.md", content)

    def _backlog(self, root: str, name: str, related_cips: list) -> str:
        cips_yaml = ", ".join(f'"{c}"' for c in related_cips)
        content = f"""---
id: "{name}"
title: "Task {name}"
status: "Ready"
priority: "Medium"
created: "2026-01-01"
last_updated: "2026-01-01"
category: "features"
owner: "Test User"
related_cips: [{cips_yaml}]
---
# Task: {name}
"""
        return self._write(root, f"backlog/features/{name}.md", content)

    def test_in_progress_cip_no_backlog_warns(self):
        """CIP In Progress with no backlog tasks → warning emitted."""
        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0001", "In Progress")
            result = ValidationResult()
            check_cip_backlog_coverage(tmp, result)
            self.assertTrue(result.has_warnings())
            messages = [m for m, _p in result.warnings]
            self.assertTrue(any("0001" in m for m in messages))

    def test_accepted_cip_no_backlog_warns(self):
        """CIP Accepted with no backlog tasks → warning emitted."""
        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0002", "Accepted")
            result = ValidationResult()
            check_cip_backlog_coverage(tmp, result)
            self.assertTrue(result.has_warnings())
            messages = [m for m, _p in result.warnings]
            self.assertTrue(any("0002" in m for m in messages))

    def test_proposed_cip_no_backlog_no_warning(self):
        """CIP Proposed with no backlog tasks → no warning (not yet active)."""
        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0003", "Proposed")
            result = ValidationResult()
            check_cip_backlog_coverage(tmp, result)
            self.assertFalse(result.has_warnings())

    def test_implemented_cip_no_backlog_no_warning(self):
        """CIP Implemented with no backlog tasks → no warning (done)."""
        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0004", "Implemented")
            result = ValidationResult()
            check_cip_backlog_coverage(tmp, result)
            self.assertFalse(result.has_warnings())

    def test_closed_cip_no_backlog_no_warning(self):
        """CIP Closed with no backlog tasks → no warning (done)."""
        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0005", "Closed")
            result = ValidationResult()
            check_cip_backlog_coverage(tmp, result)
            self.assertFalse(result.has_warnings())

    def test_in_progress_cip_with_matching_backlog_no_warning(self):
        """CIP In Progress with a matching backlog task → no warning."""
        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0006", "In Progress")
            self._backlog(tmp, "2026-01-01_task-one", ["0006"])
            result = ValidationResult()
            check_cip_backlog_coverage(tmp, result)
            self.assertFalse(result.has_warnings())

    def test_no_cip_backlog_check_flag_suppresses_warning(self):
        """--no-cip-backlog-check flag prevents warnings from this check."""
        import sys
        from scripts import validate_vibesafe_structure as v  # pyright: ignore[reportMissingImports]

        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0007", "Accepted")
            # Call main() with --no-cip-backlog-check
            with (
                unittest.mock.patch("sys.argv", [
                    "validate_vibesafe_structure.py",
                    "--root", tmp,
                    "--no-governance-drift",
                    "--no-cip-backlog-check",
                ]),
                unittest.mock.patch.object(v, "check_system_file_drift"),
                unittest.mock.patch.object(v, "print_results") as mock_print,
            ):
                try:
                    v.main()
                except SystemExit:
                    pass
            # Inspect the ValidationResult passed to print_results
            result_arg = mock_print.call_args[0][0]
            coverage_warnings = [m for m, _p in result_arg.warnings if "backlog tasks" in m]
            self.assertEqual(coverage_warnings, [])

    def test_strict_mode_exits_1_on_uncovered_cip(self):
        """--strict escalates coverage warning to failing exit code."""
        import sys
        from scripts import validate_vibesafe_structure as v  # pyright: ignore[reportMissingImports]

        with tempfile.TemporaryDirectory() as tmp:
            self._cip(tmp, "0008", "Accepted")
            with (
                unittest.mock.patch("sys.argv", [
                    "validate_vibesafe_structure.py",
                    "--root", tmp,
                    "--no-governance-drift",
                    "--strict",
                ]),
                unittest.mock.patch.object(v, "check_system_file_drift"),
            ):
                with self.assertRaises(SystemExit) as ctx:
                    v.main()
            self.assertEqual(ctx.exception.code, 1)


class TestGitHubRefNormalization(unittest.TestCase):
    """CIP-001A Phase 0: optional GitHub frontmatter normalization."""

    def test_absent_values(self):
        for value in (None, '', 'N/A', 'n/a', 'none', [], 'null'):
            ids, invalid = normalize_github_id_list(value)
            self.assertIsNone(ids, msg=f"expected absent for {value!r}")
            self.assertEqual(invalid, [])

    def test_single_int_and_list(self):
        ids, invalid = normalize_github_id_list(42)
        self.assertEqual(ids, [42])
        self.assertEqual(invalid, [])

        ids, invalid = normalize_github_id_list([101, 102])
        self.assertEqual(ids, [101, 102])
        self.assertEqual(invalid, [])

    def test_string_and_hash_prefix(self):
        ids, invalid = normalize_github_id_list("42")
        self.assertEqual(ids, [42])
        self.assertEqual(invalid, [])

        ids, invalid = normalize_github_id_list("#7")
        self.assertEqual(ids, [7])
        self.assertEqual(invalid, [])

    def test_float_integer_id(self):
        ids, invalid = normalize_github_id_list(42.0)
        self.assertEqual(ids, [42])
        self.assertEqual(invalid, [])

        ids, invalid = normalize_github_id_list(42.5)
        self.assertEqual(ids, [])
        self.assertEqual(invalid, [42.5])

    def test_list_skips_absent_entries(self):
        ids, invalid = normalize_github_id_list([1, '', None, 'N/A', 2])
        self.assertEqual(ids, [1, 2])
        self.assertEqual(invalid, [])

    def test_list_of_only_absent_is_absent(self):
        ids, invalid = normalize_github_id_list(['', 'N/A', None])
        self.assertIsNone(ids)
        self.assertEqual(invalid, [])

    def test_dedupe_preserves_order(self):
        ids, invalid = normalize_github_id_list([3, 1, 3, 2])
        self.assertEqual(ids, [3, 1, 2])
        self.assertEqual(invalid, [])

    def test_invalid_items_reported(self):
        ids, invalid = normalize_github_id_list([1, "nope", -5, True, 2])
        self.assertEqual(ids, [1, 2])
        self.assertEqual(invalid, ["nope", -5, True])

    def test_normalize_github_refs_merges_legacy(self):
        refs = normalize_github_refs({
            'github_issue': 42,
            'github_issues': [7],
            'github_prs': [101],
            'github_discussions': '3',
        })
        self.assertEqual(refs['github_issues'], [7, 42])
        self.assertEqual(refs['github_prs'], [101])
        self.assertEqual(refs['github_discussions'], [3])

    def test_normalize_github_refs_empty_frontmatter(self):
        refs = normalize_github_refs({})
        self.assertEqual(refs, {
            'github_issues': [],
            'github_prs': [],
            'github_discussions': [],
        })
        self.assertEqual(normalize_github_refs(None), refs)

    def test_validate_github_refs_noop_without_frontmatter(self):
        result = ValidationResult()
        validate_github_refs(None, '/tmp/task.md', result)
        validate_github_refs({}, '/tmp/task.md', result)
        self.assertFalse(result.has_errors())
        self.assertFalse(result.has_warnings())

    def test_validate_github_refs_warns_not_errors(self):
        result = ValidationResult()
        validate_github_refs(
            {'github_prs': [1, 'bad'], 'github_issue': 'N/A'},
            '/tmp/task.md',
            result,
        )
        self.assertFalse(result.has_errors())
        self.assertTrue(result.has_warnings())
        self.assertTrue(any('github_prs' in msg for msg, _ in result.warnings))

    def test_validate_github_refs_warns_on_bad_legacy_issue(self):
        result = ValidationResult()
        validate_github_refs({'github_issue': 'nope'}, '/tmp/task.md', result)
        self.assertFalse(result.has_errors())
        self.assertTrue(any('github_issue' in msg for msg, _ in result.warnings))

    def test_write_frontmatter_bytes_branch(self):
        """Cover dumps() returning bytes (python-frontmatter <1.2 path)."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "note.md"
            path.write_text("---\nid: x\n---\n\nbody\n", encoding="utf-8")
            with mock.patch(
                "scripts.validate_vibesafe_structure.frontmatter.dumps",
                return_value=b"---\nid: y\n---\n\nbody\n",
            ):
                self.assertTrue(write_frontmatter(str(path), {"id": "y"}))
            self.assertEqual(path.read_bytes(), b"---\nid: y\n---\n\nbody\n")

    def test_validate_yaml_frontmatter_accepts_github_fields(self):
        """Optional GitHub fields on backlog do not cause errors when valid."""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "2026-10-17_example.md"
            path.write_text(
                "---\n"
                "id: \"2026-10-17_example\"\n"
                "title: \"Example\"\n"
                "status: \"Ready\"\n"
                "priority: \"Medium\"\n"
                "created: \"2026-10-17\"\n"
                "last_updated: \"2026-10-17\"\n"
                "category: \"features\"\n"
                "related_cips: [\"001A\"]\n"
                "owner: \"Neil Lawrence\"\n"
                "github_issues: [42]\n"
                "github_prs: [101]\n"
                "github_discussions: [7]\n"
                "---\n\n# Task\n",
                encoding="utf-8",
            )
            result = ValidationResult()
            fm = validate_yaml_frontmatter('backlog', str(path), result)
            self.assertIsNotNone(fm)
            self.assertFalse(result.has_errors())
            self.assertFalse(result.has_warnings())


def _cip_text(cip_id: str, status: str, branch: Optional[str] = None) -> str:
    branch_line = f'branch: "{branch}"\n' if branch is not None else ""
    return (
        "---\n"
        f'id: "{cip_id}"\n'
        f'title: "CIP {cip_id}"\n'
        f'status: "{status}"\n'
        f"{branch_line}"
        'author: "Neil Lawrence"\n'
        'created: "2026-12-23"\n'
        'last_updated: "2026-12-23"\n'
        "---\n\n"
        f"# CIP-{cip_id}: CIP {cip_id}\n"
    )


def _backlog_text(name: str, related_cips: list) -> str:
    cips_yaml = ", ".join(f'"{c}"' for c in related_cips)
    return (
        "---\n"
        f'id: "{name}"\n'
        f'title: "Task {name}"\n'
        'status: "Ready"\n'
        'priority: "Medium"\n'
        'created: "2026-12-23"\n'
        'last_updated: "2026-12-23"\n'
        'category: "features"\n'
        'owner: "Neil Lawrence"\n'
        f"related_cips: [{cips_yaml}]\n"
        "---\n\n"
        f"# Task: {name}\n"
    )


class TestCipBranchField(unittest.TestCase):
    """CIP-001C Phase 1: optional `branch` field on CIPs."""

    def _branch_warnings(self, cip_id, status, branch=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / f"cip{cip_id}.md"
            path.write_text(_cip_text(cip_id, status, branch), encoding="utf-8")
            result = ValidationResult()
            validate_yaml_frontmatter('cip', str(path), result)
            self.assertFalse(result.has_errors(), result.errors)
            return [m for m, _p in result.warnings if "branch" in m.lower()]

    def test_branch_is_optional_cip_field(self):
        self.assertIn('branch', COMPONENT_SPECS['cip']['optional_fields'])

    def test_matching_branch_no_warning(self):
        self.assertEqual(self._branch_warnings("0001", "Accepted", "cip0001-work"), [])

    def test_branch_match_is_case_insensitive_on_hex(self):
        self.assertEqual(self._branch_warnings("001C", "In Progress", "cip001c-work"), [])

    def test_mismatched_branch_warns(self):
        warnings = self._branch_warnings("0001", "Accepted", "feature-x")
        self.assertEqual(len(warnings), 1)
        self.assertIn("cip0001-", warnings[0])

    def test_branch_for_other_cip_warns(self):
        self.assertEqual(len(self._branch_warnings("0001", "Accepted", "cip0002-work")), 1)

    def test_accepted_without_branch_advises(self):
        warnings = self._branch_warnings("0001", "Accepted")
        self.assertEqual(len(warnings), 1)
        self.assertIn("encouraged", warnings[0])

    def test_in_progress_without_branch_advises(self):
        self.assertEqual(len(self._branch_warnings("0001", "In Progress")), 1)

    def test_proposed_and_closed_without_branch_silent(self):
        self.assertEqual(self._branch_warnings("0001", "Proposed"), [])
        self.assertEqual(self._branch_warnings("0001", "Closed"), [])

    def test_never_an_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cip0001.md"
            path.write_text(_cip_text("0001", "Accepted", "nonsense"), encoding="utf-8")
            result = ValidationResult()
            validate_yaml_frontmatter('cip', str(path), result)
            self.assertFalse(result.has_errors())


class TestCipCompressedField(unittest.TestCase):
    """CIP-0011 Phase 5: closed CIPs record whether they were compressed (CIP-0013)."""

    def _compressed_warnings(self, status, compressed_line=""):
        text = _cip_text("0001", status).replace('author:', f'{compressed_line}author:', 1)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "cip0001.md"
            path.write_text(text, encoding="utf-8")
            result = ValidationResult()
            validate_yaml_frontmatter('cip', str(path), result)
            self.assertFalse(result.has_errors(), result.errors)
            return [m for m, _p in result.warnings if "compressed" in m]

    def test_compressed_is_optional_cip_field(self):
        self.assertIn('compressed', COMPONENT_SPECS['cip']['optional_fields'])

    def test_closed_without_compressed_warns(self):
        warnings = self._compressed_warnings("Closed")
        self.assertEqual(len(warnings), 1)
        self.assertIn("compressed: false", warnings[0])

    def test_closed_with_boolean_compressed_is_silent(self):
        self.assertEqual(self._compressed_warnings("Closed", "compressed: true\n"), [])
        self.assertEqual(self._compressed_warnings("Closed", "compressed: false  # pending\n"), [])

    def test_non_boolean_compressed_warns_on_any_status(self):
        for status in ("Closed", "Proposed"):
            warnings = self._compressed_warnings(status, 'compressed: "yes"\n')
            self.assertEqual(len(warnings), 1, status)
            self.assertIn("true or false", warnings[0])

    def test_open_cip_without_compressed_is_silent(self):
        self.assertEqual(self._compressed_warnings("In Progress"), [])


class TestCipBacklogCoverageBranchAware(unittest.TestCase):
    """CIP-001C Phase 1: coverage follows the declared work branch."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, rel, content):
        path = Path(self.root) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _git(self, *args):
        import subprocess
        subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True, text=True)

    def _init_repo(self):
        self._git("init", "-q", "-b", "main")
        self._git("config", "user.name", "Test Human")
        self._git("config", "user.email", "test@example.invalid")
        self._git("config", "commit.gpgsign", "false")

    def _commit_all(self, message):
        self._git("add", "-A")
        self._git("commit", "-q", "--no-verify", "-m", message)

    def _coverage(self):
        result = ValidationResult()
        check_cip_backlog_coverage(self.root, result)
        return result

    def test_branch_declared_not_a_repo_gives_info_not_warning(self):
        self._write("cip/cip0001.md", _cip_text("0001", "Accepted", "cip0001-work"))
        result = self._coverage()
        self.assertFalse(result.has_warnings(), result.warnings)
        self.assertTrue(any("cip0001-work" in m for m in result.info))

    def test_tasks_on_declared_branch_satisfy_coverage_from_main(self):
        self._init_repo()
        self._write("cip/cip0001.md", _cip_text("0001", "Accepted", "cip0001-work"))
        self._commit_all("accept")
        self._git("checkout", "-q", "-b", "cip0001-work")
        self._write("backlog/features/2026-12-23_task.md", _backlog_text("2026-12-23_task", ["0001"]))
        self._commit_all("tasks on branch")
        self._git("checkout", "-q", "main")
        result = self._coverage()
        self.assertFalse(result.has_warnings(), result.warnings)

    def test_declared_branch_without_tasks_warns_naming_branch(self):
        self._init_repo()
        self._write("cip/cip0001.md", _cip_text("0001", "Accepted", "cip0001-work"))
        self._commit_all("accept")
        self._git("branch", "cip0001-work")
        result = self._coverage()
        messages = [m for m, _p in result.warnings]
        self.assertEqual(len(messages), 1)
        self.assertIn("cip0001-work", messages[0])

    def test_declared_branch_absent_locally_gives_info(self):
        self._init_repo()
        self._write("cip/cip0001.md", _cip_text("0001", "Accepted", "cip0001-work"))
        self._commit_all("accept")
        result = self._coverage()
        self.assertFalse(result.has_warnings(), result.warnings)
        self.assertTrue(any("cip0001-work" in m for m in result.info))

    def test_on_declared_branch_without_tasks_warns(self):
        self._init_repo()
        self._write("cip/cip0001.md", _cip_text("0001", "In Progress", "cip0001-work"))
        self._commit_all("accept")
        self._git("checkout", "-q", "-b", "cip0001-work")
        result = self._coverage()
        self.assertEqual(len(result.warnings), 1)

    def test_tasks_on_current_checkout_still_count(self):
        self._init_repo()
        self._write("cip/cip0001.md", _cip_text("0001", "Accepted", "cip0001-work"))
        self._write("backlog/features/2026-12-23_task.md", _backlog_text("2026-12-23_task", ["0001"]))
        self._commit_all("deferred tasks on main")
        result = self._coverage()
        self.assertFalse(result.has_warnings(), result.warnings)
        self.assertEqual([m for m in result.info if "cip0001-work" in m], [])

    def test_branch_tree_skips_non_task_empty_and_malformed_files(self):
        self._init_repo()
        self._write("cip/cip0001.md", _cip_text("0001", "Accepted", "cip0001-work"))
        self._commit_all("accept")
        self._git("checkout", "-q", "-b", "cip0001-work")
        self._write("backlog/README.md", _backlog_text("readme", ["0001"]))
        self._write("backlog/features/2026-12-23_empty.md", "")
        self._write("backlog/features/2026-12-23_bad.md", "---\nrelated_cips: [unclosed\n---\n")
        self._commit_all("only unusable files reference the CIP")
        self._git("checkout", "-q", "main")
        result = self._coverage()
        self.assertEqual(len(result.warnings), 1)
        self.assertIn("cip0001-work", result.warnings[0][0])

    def test_git_output_returns_none_when_git_cannot_run(self):
        from scripts import validate_vibesafe_structure as v  # pyright: ignore[reportMissingImports]
        with unittest.mock.patch("subprocess.run", side_effect=FileNotFoundError("git")):
            self.assertIsNone(v._git_output(self.root, "status"))

    def test_branch_unset_keeps_existing_warning(self):
        self._init_repo()
        self._write("cip/cip0001.md", _cip_text("0001", "Accepted"))
        self._commit_all("accept")
        result = self._coverage()
        self.assertEqual(len(result.warnings), 1)


class TestCipNumberCollision(unittest.TestCase):
    """CIP-001C Phase 5: warn when a local CIP id collides with a different title on origin/<default>."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = self._tmp.name

    def tearDown(self):
        self._tmp.cleanup()

    def _write(self, rel, content):
        path = Path(self.root) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def _cip_with_title(self, cip_id, title, status="Proposed"):
        return (
            "---\n"
            f'id: "{cip_id}"\n'
            f'title: "{title}"\n'
            f'status: "{status}"\n'
            'author: "Neil Lawrence"\n'
            'created: "2026-12-23"\n'
            'last_updated: "2026-12-23"\n'
            "---\n\n"
            f"# CIP-{cip_id}: {title}\n"
        )

    def _git(self, *args):
        import subprocess
        subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True, text=True)

    def _init_repo(self):
        self._git("init", "-q", "-b", "main")
        self._git("config", "user.name", "Test Human")
        self._git("config", "user.email", "test@example.invalid")
        self._git("config", "commit.gpgsign", "false")

    def _commit_all(self, message):
        self._git("add", "-A")
        self._git("commit", "-q", "--no-verify", "-m", message)

    def _run_check(self):
        from scripts.validate_vibesafe_structure import check_cip_number_collisions  # pyright: ignore[reportMissingImports]
        result = ValidationResult()
        check_cip_number_collisions(self.root, result)
        return result

    def test_same_id_different_title_on_origin_main_warns(self):
        self._init_repo()
        self._write("cip/cip001B.md", self._cip_with_title("001B", "Native Claude Code and Codex Setup"))
        self._commit_all("remote cip")
        self._git("update-ref", "refs/remotes/origin/main", "HEAD")
        self._write("cip/cip001B.md", self._cip_with_title("001B", "CIP-Owned Work Branches"))
        result = self._run_check()
        self.assertFalse(result.has_errors())
        messages = [m for m, _p in result.warnings]
        self.assertEqual(len(messages), 1)
        self.assertIn("Native Claude Code and Codex Setup", messages[0])
        self.assertIn("CIP-Owned Work Branches", messages[0])
        self.assertIn("origin/main", messages[0])

    def test_same_id_same_title_on_origin_main_silent(self):
        self._init_repo()
        self._write("cip/cip001B.md", self._cip_with_title("001B", "Native Claude Code and Codex Setup"))
        self._commit_all("remote cip")
        self._git("update-ref", "refs/remotes/origin/main", "HEAD")
        result = self._run_check()
        self.assertFalse(result.has_warnings(), result.warnings)

    def test_origin_head_custom_default_branch_used(self):
        self._init_repo()
        self._write("cip/cip001B.md", self._cip_with_title("001B", "Remote Trunk CIP"))
        self._commit_all("remote cip")
        self._git("update-ref", "refs/remotes/origin/trunk", "HEAD")
        self._git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/trunk")
        self._write("cip/cip001B.md", self._cip_with_title("001B", "Local Colliding CIP"))
        result = self._run_check()
        messages = [m for m, _p in result.warnings]
        self.assertEqual(len(messages), 1)
        self.assertIn("origin/trunk", messages[0])

    def test_missing_remote_ref_silent_and_never_fetches(self):
        from scripts import validate_vibesafe_structure as v  # pyright: ignore[reportMissingImports]
        self._init_repo()
        self._write("cip/cip001B.md", self._cip_with_title("001B", "Local Only CIP"))
        self._commit_all("local cip")
        calls = []
        real_git = v._git_output
        with unittest.mock.patch.object(v, "_git_output", side_effect=lambda r, *a: calls.append(a) or real_git(r, *a)):
            result = self._run_check()
        self.assertFalse(result.has_warnings(), result.warnings)
        self.assertFalse(any("fetch" in a for a in calls))

    def _remote_with(self, files):
        """Commit {path: content} as the fake origin/main tree, then remove them from the working tree."""
        self._init_repo()
        for rel, content in files.items():
            self._write(rel, content)
        self._commit_all("remote state")
        self._git("update-ref", "refs/remotes/origin/main", "HEAD")
        for rel in files:
            (Path(self.root) / rel).unlink()

    def test_unquoted_numeric_ids_use_filename_number(self):
        remote = self._cip_with_title("0011", "Remote Numeric").replace('id: "0011"', "id: 0011")
        self._remote_with({"cip/cip0011.md": remote})
        self._write("cip/cip0011.md", self._cip_with_title("0011", "Local Numeric").replace('id: "0011"', "id: 0011"))
        result = self._run_check()
        self.assertEqual(len(result.warnings), 1)
        self.assertIn("'0011'", result.warnings[0][0])

    def test_remote_without_cip_directory_silent(self):
        self._remote_with({"README.md": "# project\n"})
        self._write("cip/cip0001.md", self._cip_with_title("0001", "Local"))
        self.assertFalse(self._run_check().has_warnings())

    def test_remote_system_empty_malformed_and_untitled_files_ignored(self):
        self._remote_with({
            "cip/README.md": self._cip_with_title("0001", "Readme Pretending"),
            "cip/cip_template.md": self._cip_with_title("0001", "Template Pretending"),
            "cip/notes.md": self._cip_with_title("0001", "Not A CIP Name"),
            "cip/cip0002.md": "",
            "cip/cip0003.md": "---\ntitle: [unclosed\n---\n",
            "cip/cip0004.md": '---\nid: "0004"\nstatus: "Proposed"\n---\n',
        })
        self._write("cip/cip0001.md", self._cip_with_title("0001", "Local"))
        self._write("cip/cip0004.md", self._cip_with_title("0004", "Local Four"))
        self.assertFalse(self._run_check().has_warnings())

    def test_local_cip_without_frontmatter_skipped(self):
        self._remote_with({"cip/cip0001.md": self._cip_with_title("0001", "Remote")})
        self._write("cip/cip0001.md", "# CIP-0001: No frontmatter\n")
        self.assertFalse(self._run_check().has_warnings())

    def test_collision_check_runs_from_main(self):
        from scripts import validate_vibesafe_structure as v  # pyright: ignore[reportMissingImports]
        self._remote_with({"cip/cip0001.md": self._cip_with_title("0001", "Remote")})
        self._write("cip/cip0001.md", self._cip_with_title("0001", "Local"))
        with unittest.mock.patch("sys.argv", ["validate_vibesafe_structure.py", "--root", self.root,
                                              "--no-governance-drift", "--no-cip-backlog-check"]), \
             unittest.mock.patch.object(v, "check_system_file_drift"), \
             unittest.mock.patch.object(v, "print_results") as mock_print:
            with self.assertRaises(SystemExit):
                v.main()
        warnings = [m for m, _p in mock_print.call_args[0][0].warnings]
        self.assertTrue(any("collides" in m for m in warnings), warnings)

    def test_hex_id_case_insensitive_collision(self):
        self._init_repo()
        self._write("cip/cip001b.md", self._cip_with_title("001b", "Remote Lowercase"))
        self._commit_all("remote cip")
        self._git("update-ref", "refs/remotes/origin/main", "HEAD")
        (Path(self.root) / "cip" / "cip001b.md").unlink()
        self._write("cip/cip001B.md", self._cip_with_title("001B", "Local Uppercase"))
        result = self._run_check()
        self.assertEqual(len(result.warnings), 1)


if __name__ == '__main__':
    unittest.main()

