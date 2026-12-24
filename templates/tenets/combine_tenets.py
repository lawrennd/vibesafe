#!/usr/bin/env python3
"""
Script to combine individual tenet files into a single document.
Also creates a YAML representation for machine processing.
"""

import os
import re
import glob
from collections import OrderedDict
from datetime import datetime

# Optional import for YAML functionality
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


TENET_STATUSES = ("Active", "Under Review", "Archived")

# Body fields, written either as "**Field**: text" or as a "## Field" section.
_TENET_FIELDS = (
    ("description", "Description"),
    ("quote", "Quote"),
    ("examples", "Examples"),
    ("counter_examples", "Counter-examples"),
    ("conflicts", "Conflicts"),
)


def split_frontmatter(content):
    """Return (frontmatter dict, body). Works without PyYAML for simple ``key: value`` lines."""
    if not content.startswith('---'):
        return {}, content
    end = re.search(r'^---\s*$', content[3:], re.MULTILINE)
    if not end:
        return {}, content
    raw = content[3:3 + end.start()]
    body = content[3 + end.end():]
    if YAML_AVAILABLE:
        try:
            data = yaml.safe_load(raw)
            return (data if isinstance(data, dict) else {}), body
        except yaml.YAMLError:
            return {}, body
    data = {}
    for line in raw.splitlines():
        match = re.match(r'^([A-Za-z_]+):\s*(.*?)\s*$', line)
        if match:
            data[match.group(1)] = match.group(2).strip('"\'')
    return data, body


def _body_field(body, label):
    bold = re.search(rf'\*\*{re.escape(label)}\*\*:[ \t]*(.*?)(?=\n\*\*[A-Z][\w-]*\*\*:|\n## |\Z)', body, re.DOTALL)
    if bold and bold.group(1).strip():
        return bold.group(1).strip()
    section = re.search(rf'^## {re.escape(label)}[ \t]*\n(.*?)(?=^## |\Z)', body, re.DOTALL | re.MULTILINE)
    if section and section.group(1).strip():
        return section.group(1).strip()
    return None


def parse_tenet(content):
    """Parse a tenet in either body format; frontmatter ``title``/``status``/``id`` take precedence."""
    frontmatter, body = split_frontmatter(content)
    metadata = OrderedDict()

    tenet_id = frontmatter.get('id') or (re.search(r'^## Tenet: (\S+)', body, re.MULTILINE) or [None, None])[1]
    if tenet_id:
        metadata['id'] = str(tenet_id).strip()

    title = frontmatter.get('title')
    if not title:
        bold = re.search(r'\*\*Title\*\*:[ \t]*(.+)', body)
        heading = re.search(r'^# Project Tenet:[ \t]*(.+)', body, re.MULTILINE)
        title = (bold or heading).group(1) if (bold or heading) else None
    if title:
        metadata['title'] = str(title).strip()

    for key, label in _TENET_FIELDS:
        value = _body_field(body, label)
        if value is not None:
            metadata[key] = value
    if 'quote' in metadata:
        quoted = re.match(r'^\*?"(.+?)"\*?$', metadata['quote'], re.DOTALL)
        if quoted:
            metadata['quote'] = quoted.group(1).strip()

    version = re.search(r'\*\*Version\*\*:[ \t]*(.+)', body)
    if version:
        metadata['version'] = version.group(1).strip()

    metadata['status'] = str(frontmatter.get('status') or 'Active').strip()
    return metadata


def is_archived(metadata):
    return metadata.get('status', '').lower() == 'archived'


def extract_tenet_metadata(file_path):
    """Extract metadata from a tenet markdown file."""
    with open(file_path, 'r', encoding='utf-8') as file:
        return parse_tenet(file.read())


def combine_tenets(directory, output_md, output_yaml):
    """Combine individual tenet files into a single markdown and YAML file, leaving out Archived tenets."""
    files = sorted(f for f in glob.glob(os.path.join(directory, '*.md')) if os.path.basename(f) not in NOT_TENETS)

    tenets = []
    tenets_yaml = []
    for file_path in files:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        metadata = parse_tenet(content)
        if is_archived(metadata):
            continue
        tenets.append(content)
        tenets_yaml.append(dict(metadata))

    with open(output_md, 'w', encoding='utf-8') as file:
        file.write(f"# {os.path.basename(directory).capitalize()} Tenets\n\n")
        file.write(f"*Generated on {datetime.now().strftime('%Y-%m-%d')}*\n\n")
        file.write("This document combines all individual tenet files from the project.\n\n")
        file.write("\n\n".join(tenets))

    if YAML_AVAILABLE:
        with open(output_yaml, 'w', encoding='utf-8') as file:
            yaml.dump({'tenets': tenets_yaml}, file, default_flow_style=False, sort_keys=False)
    else:
        print("Warning: PyYAML not available, skipping YAML output")


def extract_tenet_metadata_for_cursor_rules(content):
    """Extract metadata from tenet content for cursor rule generation."""
    return parse_tenet(content)


def generate_cursor_rule_content(tenet_metadata):
    """Generate cursor rule content from tenet metadata."""
    rule_content = f"""---
description: "Project Tenet: {tenet_metadata.get('title', 'Unknown')}"
globs: "**/*"
alwaysApply: true
---

# Project Tenet: {tenet_metadata.get('title', 'Unknown')}

## Description
{tenet_metadata.get('description', 'No description provided.')}

## Quote
*"{tenet_metadata.get('quote', 'No quote provided.')}"*

## Examples
{tenet_metadata.get('examples', 'No examples provided.')}

## Counter-examples
{tenet_metadata.get('counter_examples', 'No counter-examples provided.')}

## Conflicts
{tenet_metadata.get('conflicts', 'No conflicts documented.')}
"""
    return rule_content


# Markdown files the installer places in tenets/ that are not tenets. The
# template in particular must not become an always-applied rule.
NOT_TENETS = {"README.md", "tenet_template.md", "vibesafe-tenets.md"}


def generate_cursor_rules_from_tenets(tenets_directory, output_directory):
    """Generate cursor rules from project tenets."""
    from pathlib import Path
    
    tenets_dir = Path(tenets_directory)
    output_dir = Path(output_directory)
    
    # Create output directory if it doesn't exist
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Find all tenet files recursively
    for tenet_file in sorted(tenets_dir.rglob("*.md")):
        if tenet_file.name in NOT_TENETS:
            continue

        tenet_id = tenet_file.stem
        rule_file = output_dir / f"project_tenet_{tenet_id}.mdc"
        with open(tenet_file, 'r', encoding='utf-8') as f:
            metadata = parse_tenet(f.read())

        # Archived tenets no longer guide agents, so their generated rule goes too.
        if is_archived(metadata):
            if rule_file.exists():
                rule_file.unlink()
                print(f"Removed rule for archived tenet: {rule_file}")
            continue

        # project_tenet_*.mdc files are generated (and gitignored), so refresh them when the tenet changes.
        rule_content = generate_cursor_rule_content(metadata)
        if rule_file.exists() and rule_file.read_text(encoding='utf-8') == rule_content:
            continue
        with open(rule_file, 'w', encoding='utf-8') as f:
            f.write(rule_content)
        print(f"Generated cursor rule: {rule_file}")

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description='Process project tenets')
    
    # New platform-neutral flag (CIP-0012 Phase 2)
    parser.add_argument('--generate-prompts', action='store_true',
                       help='Generate AI prompts from project tenets (platform-neutral base format)')
    
    # Legacy flag for backward compatibility (deprecated)
    parser.add_argument('--generate-cursor-rules', action='store_true',
                       help='(Deprecated: use --generate-prompts) Generate cursor rules from project tenets')
    
    parser.add_argument('--platform', default='cursor',
                       choices=['cursor', 'copilot', 'claude', 'codex', 'all'],
                       help='Target platform for prompt generation (default: cursor for backward compatibility)')
    
    parser.add_argument('--tenets-dir', default='.',
                       help='Directory containing tenet files (default: current directory)')
    
    parser.add_argument('--output-dir', default=None,
                       help='Output directory (default: .cursor/rules for legacy compatibility)')
    
    args = parser.parse_args()
    
    # Handle legacy flag with deprecation warning
    if args.generate_cursor_rules:
        print("⚠️  Warning: --generate-cursor-rules is deprecated, use --generate-prompts instead")
        args.generate_prompts = True
        if args.output_dir is None:
            args.output_dir = '.cursor/rules'  # Legacy default
    
    # Set default output directory based on mode
    if args.output_dir is None:
        args.output_dir = '.cursor/rules'  # Default for backward compatibility
    
    if args.generate_prompts or args.generate_cursor_rules:
        print(f"Generating prompts from project tenets for platform: {args.platform}...")
        generate_cursor_rules_from_tenets(args.tenets_dir, args.output_dir)
    else:
        # Original behavior - combine VibeSafe tenets
        combine_tenets(
            'vibesafe',
            'vibesafe-tenets.md',
            'vibesafe-tenets.yaml'
        )
        
        print("Tenets combined successfully!") 