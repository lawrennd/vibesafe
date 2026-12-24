#!/usr/bin/env python3
"""What's Next Script for VibeSafe.

This script summarizes the current project status and identifies pending tasks,
helping LLMs quickly understand project context and prioritize future work.

The script provides a comprehensive overview of:
- Git repository status
- CIP (Change Implementation Proposal) status
- Backlog item status
- Tenet health and requirement coverage

The script accepts status values in multiple formats for backlog items:
- Lowercase with underscores: "proposed", "in_progress", "completed"
- Capitalized with spaces: "Proposed", "In Progress", "Completed"  
- Mixed case: "Ready", "abandoned", etc.
All formats are normalized internally to lowercase with underscores.

Usage:
    python whats_next.py [--no-git] [--no-color] [--cip-only] [--backlog-only] [--requirements-only] [--tenets-only] [--compression-check]

Options:
    --no-git              Skip Git status information
    --no-color            Disable colored output
    --cip-only            Show only CIP status
    --backlog-only        Show only backlog status
    --requirements-only   Show only requirements status
    --tenets-only         Show only tenet health
    --compression-check   Show compression candidates (closed CIPs needing documentation)

Returns:
    None. Outputs formatted status information to stdout.
"""

import os
import sys
import json
import shutil
import subprocess
import re
import glob
import argparse
import importlib.util
from datetime import datetime
import yaml
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple

# ANSI color codes for terminal output
class Colors:
    """ANSI color codes for terminal output.
    
    This class provides color constants for terminal output formatting.
    Colors can be disabled using the disable() class method.
    """
    
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'

    @classmethod
    def disable(cls):
        """Disable all colors by setting them to empty strings."""
        cls.HEADER = ''
        cls.BLUE = ''
        cls.GREEN = ''
        cls.YELLOW = ''
        cls.RED = ''
        cls.ENDC = ''
        cls.BOLD = ''
        cls.UNDERLINE = ''

def _load_local_module(path: str = ".vibesafe/whats_next_local.py"):
    """Discover and load the optional project-local extension module.

    Args:
        path: Location of the local module relative to the working directory.

    Returns:
        The loaded module object on success, None if the file does not exist or
        fails to import (import errors are printed as warnings).
    """
    if not os.path.exists(path):
        return None
    try:
        spec = importlib.util.spec_from_file_location("whats_next_local", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    except Exception as exc:
        print(f"\u26a0\ufe0f  Warning: could not load {path}: {exc}")
        return None


CIP_STATUSES = ('proposed', 'accepted', 'in_progress', 'implemented', 'closed', 'rejected', 'deferred')


def normalize_status(status):
    """Normalize status to lowercase with underscores."""
    if not status:
        return None
    # Convert to lowercase and replace spaces with underscores
    return status.lower().replace(' ', '_').replace('-', '_')

def print_section(title: str):
    """Print a formatted section header.
    
    Args:
        title: The title text to display in the section header.
    """
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{title.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}\n")

def run_command(command: List[str]) -> Tuple[str, int]:
    """Run a shell command and return its output and exit code.
    
    Args:
        command: List of command and arguments to run.
        
    Returns:
        Tuple containing:
            - Command output as string
            - Exit code as integer
    """
    try:
        result = subprocess.run(
            command, 
            capture_output=True, 
            text=True, 
            check=False
        )
        return result.stdout.strip(), result.returncode
    except Exception as e:
        return f"Error executing command: {e}", 1

def get_git_status() -> Dict[str, Any]:
    """Get Git repository status information.
    
    Collects information about:
    - Current branch
    - Recent commits (last 5)
    - Modified files
    - Untracked files
    
    Returns:
        Dictionary containing Git status information.
    """
    git_info = {}
    
    # Get current branch
    branch_output, _ = run_command(['git', 'branch', '--show-current'])
    git_info['current_branch'] = branch_output
    
    # Get recent commits
    commits_output, _ = run_command(['git', 'log', '--oneline', '-n', '5'])
    git_info['recent_commits'] = [
        {
            'hash': line.split(' ')[0],
            'message': ' '.join(line.split(' ')[1:])
        }
        for line in commits_output.split('\n') if line.strip()
    ]
    
    # Get modified/untracked files
    status_output, _ = run_command(['git', 'status', '--porcelain'])
    git_info['modified_files'] = []
    git_info['untracked_files'] = []
    
    for line in status_output.split('\n'):
        if not line.strip():
            continue
        status = line[:2]
        file_path = line[3:].strip()
        
        if status.startswith('??'):
            git_info['untracked_files'].append(file_path)
        else:
            git_info['modified_files'].append({
                'status': status.strip(),
                'path': file_path
            })
    
    return git_info


def detect_governance_drift(git_info: Dict[str, Any]) -> List[str]:
    """
    Detect "governance drift": implementation changes without corresponding planning artifacts.

    This is a lightweight heuristic intended to catch "own goals" where we implement policy
    or tooling changes (scripts/templates/tests) without updating the VibeSafe planning layer
    (CIPs/backlog), and/or without aligning the change to requirements.
    """
    if not git_info:
        return []

    modified_paths = [m.get('path') for m in git_info.get('modified_files', []) if m.get('path')]
    untracked_paths = list(git_info.get('untracked_files', []) or [])
    changed = modified_paths + untracked_paths
    if not changed:
        return []

    def any_prefix(prefixes: Tuple[str, ...]) -> bool:
        return any(p.startswith(prefixes) for p in changed)

    # "Implementation" here includes tooling and validators: it's where behavior changes.
    implementation_prefixes = (
        "scripts/",
        "templates/scripts/",
        "tests/",
        "install-minimal.sh",
        "install-whats-next.sh",
        "whats-next",
        "combine_tenets.py",
        "tenets/combine_tenets.py",
        "templates/.cursor/rules/",
    )
    planning_prefixes = ("cip/", "backlog/")
    requirements_prefixes = ("requirements/",)
    tenet_prefixes = ("tenets/",)

    has_impl = any_prefix(implementation_prefixes) or any(p.endswith(".py") for p in changed)
    has_planning = any_prefix(planning_prefixes)
    has_requirements = any_prefix(requirements_prefixes)
    has_tenets = any_prefix(tenet_prefixes)

    suggestions: List[str] = []

    # Core heuristic: if you changed implementation but didn't touch CIP/backlog, call it out.
    if has_impl and not has_planning:
        suggestions.append(
            f"{Colors.YELLOW}Governance drift check:{Colors.ENDC} "
            "Implementation/tooling changes detected without any CIP/backlog updates. "
            "Consider creating/updating a CIP (HOW) and/or a backlog task (DO) to record intent and accountability."
        )

    # If you changed requirements and implementation but didn't touch CIP/backlog, that's often the specific "own goal".
    if has_impl and has_requirements and not has_planning:
        suggestions.append(
            f"{Colors.YELLOW}Traceability gap check:{Colors.ENDC} "
            "Requirements (WHAT) changed alongside implementation (HOW/DO), but no CIP/backlog changed. "
            "This often means we skipped documenting HOW (CIP) or DO (task)."
        )

    # Tenet changes paired with implementation changes should usually be reflected in requirements/CIPs.
    if has_impl and has_tenets and not (has_requirements or has_planning):
        suggestions.append(
            f"{Colors.YELLOW}Tenet→implementation check:{Colors.ENDC} "
            "Tenets (WHY) and implementation changed together, but no requirements/CIPs/backlog were updated. "
            "Consider adding a requirement to encode WHAT the tenet implies, and a CIP/task if behavior changed."
        )

    return suggestions

def extract_frontmatter(file_path: str) -> Optional[Dict[str, Any]]:
    """Extract YAML frontmatter from a markdown file if it exists.
    
    Args:
        file_path: Path to the markdown file.
        
    Returns:
        Dictionary containing frontmatter data if found, None otherwise.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if the file has YAML frontmatter (between --- markers)
        frontmatter_match = re.search(r'^---\s*\n(.*?)\n---\s*\n', content, re.DOTALL)
        if frontmatter_match:
            yaml_content = frontmatter_match.group(1)
            return yaml.safe_load(yaml_content)
    except Exception as e:
        print(f"Error reading frontmatter from {file_path}: {e}")
    
    return None

def has_expected_frontmatter(file_path: str, expected_keys: List[str]) -> bool:
    """Check if a file has all the expected frontmatter keys.
    
    Args:
        file_path: Path to the markdown file.
        expected_keys: List of required frontmatter keys.
        
    Returns:
        True if all expected keys are present, False otherwise.
    """
    frontmatter = extract_frontmatter(file_path)
    if not frontmatter:
        return False
    
    for key in expected_keys:
        if key not in frontmatter:
            return False
    
    return True

def load_documentation_spec(vibesafe_dir: str = ".vibesafe") -> Optional[Dict[str, Any]]:
    """Load documentation specification from .vibesafe/documentation.yml.
    
    Tries multiple locations in order of preference:
    1. .vibesafe/documentation.yml
    2. .vibesafe/docs.yml
    3. docs/.vibesafe.yml
    
    Args:
        vibesafe_dir: Directory containing VibeSafe configuration.
        
    Returns:
        Dictionary containing documentation specification, or None if not found/invalid.
    """
    locations = [
        os.path.join(vibesafe_dir, "documentation.yml"),
        os.path.join(vibesafe_dir, "docs.yml"),
        os.path.join("docs", ".vibesafe.yml"),
    ]
    
    for spec_file in locations:
        if os.path.exists(spec_file):
            try:
                with open(spec_file, 'r', encoding='utf-8') as f:
                    spec = yaml.safe_load(f)
                    if spec and 'documentation' in spec:
                        return spec
            except yaml.YAMLError as e:
                print(f"⚠️  Could not parse {spec_file}")
                print(f"Error: {e}")
                print(f"→ Fix or remove file to continue")
                return None
            except Exception as e:
                print(f"Error reading {spec_file}: {e}")
                return None
    
    return None

def detect_cip_type(cip_path: str, cip_info: Dict[str, Any]) -> str:
    """Detect CIP type from tags, title, and content.
    
    Detection order:
    1. Explicit 'type' field in frontmatter
    2. Tags in frontmatter (e.g., ['infrastructure'])
    3. Keywords in title
    4. Keywords in summary/motivation (first 500 chars of content)
    5. Default to 'guides'
    
    Args:
        cip_path: Path to the CIP file.
        cip_info: Dictionary containing CIP frontmatter and metadata.
        
    Returns:
        String indicating CIP type: 'infrastructure', 'feature', 'process', or 'guides'
    """
    # Type keywords for each category
    type_keywords = {
        'infrastructure': ['install', 'architecture', 'system', 'deployment', 'setup', 'structure'],
        'feature': ['implement', 'add', 'create', 'functionality', 'user', 'interface'],
        'process': ['workflow', 'process', 'methodology', 'compression', 'lifecycle', 'documentation'],
    }
    
    # 1. Check explicit type field
    if 'type' in cip_info:
        cip_type = cip_info['type'].lower()
        if cip_type in type_keywords or cip_type == 'guides':
            return cip_type
    
    # 2. Check tags
    if 'tags' in cip_info and isinstance(cip_info['tags'], list):
        for tag in cip_info['tags']:
            tag_lower = tag.lower()
            if tag_lower in type_keywords or tag_lower == 'guides':
                return tag_lower
            # Check if tag contains type keywords
            for cip_type, keywords in type_keywords.items():
                if any(keyword in tag_lower for keyword in keywords):
                    return cip_type
    
    # 3. Check title
    title = cip_info.get('title', '').lower()
    for cip_type, keywords in type_keywords.items():
        if any(keyword in title for keyword in keywords):
            return cip_type
    
    # 4. Check content (first 500 chars after frontmatter)
    try:
        with open(cip_path, 'r', encoding='utf-8') as f:
            content = f.read()
        # Skip frontmatter
        content_match = re.search(r'^---\s*\n.*?\n---\s*\n(.{0,500})', content, re.DOTALL)
        if content_match:
            sample = content_match.group(1).lower()
            for cip_type, keywords in type_keywords.items():
                if sum(sample.count(keyword) for keyword in keywords) >= 2:
                    return cip_type
    except Exception:
        pass
    
    # 5. Default to guides
    return 'guides'

def get_compression_target(cip_type: str, doc_spec: Optional[Dict[str, Any]]) -> Optional[str]:
    """Get compression target location for a CIP type.
    
    Args:
        cip_type: Type of CIP ('infrastructure', 'feature', 'process', 'guides').
        doc_spec: Documentation specification dictionary (from load_documentation_spec).
        
    Returns:
        Target file/directory path, or None if no spec available.
    """
    if not doc_spec:
        return None
    
    targets = doc_spec.get('documentation', {}).get('targets', {})
    if not targets:
        return None
    
    # Get target for this CIP type
    target = targets.get(cip_type)
    
    # If no specific target, try 'guides' as fallback
    if not target and cip_type != 'guides':
        target = targets.get('guides')
    
    return target

def scan_cips() -> Dict[str, Any]:
    """Scan all CIP files and collect their status.
    
    Collects information about:
    - Total number of CIPs
    - CIPs with/without frontmatter
    - CIPs by status (every status the structure validator allows for CIPs)
    - CIP details including title and dates
    
    Returns:
        Dictionary containing CIP status information.
    """
    cips_info = {
        'total': 0,
        'with_frontmatter': 0,
        'without_frontmatter': [],
        'by_status': {status: [] for status in CIP_STATUSES},
    }
    
    for cip_file in sorted(glob.glob('cip/cip*.md')):
        if cip_file == 'cip/cip_template.md':
            continue
            
        cips_info['total'] += 1
        file_id = os.path.basename(cip_file).replace('.md', '')
        
        frontmatter = extract_frontmatter(cip_file)
        if frontmatter:
            cips_info['with_frontmatter'] += 1
            status = normalize_status(str(frontmatter.get('status', 'unknown')))
            entry = {
                'id': file_id,
                'title': frontmatter.get('title', 'Untitled'),
            }
            if frontmatter.get('branch'):
                entry['branch'] = str(frontmatter['branch']).strip()
            refs = github_refs(frontmatter)
            if refs:
                entry['github'] = refs
            if status == 'proposed':
                entry['date'] = frontmatter.get('created', 'Unknown')
            elif status == 'closed':
                entry.update({
                    'last_updated': frontmatter.get('last_updated', ''),
                    'compressed': frontmatter.get('compressed', False),
                    'priority': frontmatter.get('priority', 'Medium').lower() if 'priority' in frontmatter else 'medium'
                })
        else:
            # Extract information from CIP using regex if no frontmatter
            with open(cip_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            title_match = re.search(r'# CIP-[0-9A-F]+:\s*(.*)', content)
            title = title_match.group(1) if title_match else "Untitled"
            status = _status_from_checklist(content)
            
            cips_info['without_frontmatter'].append({
                'id': file_id,
                'title': title,
                'path': cip_file
            })
            
            entry = {'id': file_id, 'title': title, 'no_frontmatter': True}
            if status == 'closed':
                entry.update({'last_updated': '', 'compressed': False, 'priority': 'medium'})
        
        if status in cips_info['by_status']:
            cips_info['by_status'][status].append(entry)
    
    return cips_info


def _git_local_branches() -> set:
    output, code = run_command(['git', 'for-each-ref', '--format=%(refname:short)', 'refs/heads/'])
    return set(output.split()) if code == 0 else set()


def detect_default_branch() -> str:
    """The repository's default branch, determined without network access.

    Uses the remote's recorded HEAD (``refs/remotes/origin/HEAD``) when present,
    otherwise a local ``main`` or ``master``, otherwise ``main``.
    """
    output, code = run_command(['git', 'symbolic-ref', '--quiet', '--short', 'refs/remotes/origin/HEAD'])
    if code == 0 and output.strip():
        return output.strip().split('/', 1)[-1]
    local = _git_local_branches()
    for candidate in ('main', 'master'):
        if candidate in local:
            return candidate
    return 'main'


def _git_worktrees_by_branch() -> Dict[str, str]:
    output, code = run_command(['git', 'worktree', 'list', '--porcelain'])
    if code != 0:
        return {}
    worktrees: Dict[str, str] = {}
    path = None
    for line in output.splitlines():
        if line.startswith('worktree '):
            path = line[len('worktree '):]
        elif line.startswith('branch refs/heads/') and path:
            worktrees[line[len('branch refs/heads/'):]] = path
    return worktrees


def _frontmatter_status(text: str) -> Optional[str]:
    try:
        status = (yaml.safe_load(text.split('---', 2)[1]) or {}).get('status')
    except (yaml.YAMLError, IndexError, AttributeError):
        return None
    return str(status) if status else None


def _unpushed_cip_locks(default_branch: str) -> List[str]:
    """Return CIP ids added or accepted on ``refs/heads/<default>`` not yet on ``origin/<default>``."""
    local_ref = f'refs/heads/{default_branch}'
    remote_ref = f'refs/remotes/origin/{default_branch}'
    local_sha, lc = run_command(['git', 'rev-parse', '--verify', '--quiet', local_ref])
    _, rc = run_command(['git', 'rev-parse', '--verify', '--quiet', remote_ref])
    if lc != 0 or rc != 0 or not local_sha.strip():
        return []
    base, bc = run_command(['git', 'merge-base', remote_ref, local_ref])
    if bc != 0 or not base.strip() or base.strip() == local_sha.strip():
        return []
    diff_out, dc = run_command(['git', 'diff', '--name-status', base.strip(), local_ref, '--', 'cip/'])
    if dc != 0 or not diff_out.strip():
        return []

    unlocked: List[str] = []
    for line in diff_out.splitlines():
        parts = line.split('\t')
        code, path = parts[0], parts[-1]
        base_name = os.path.basename(path)
        if base_name == 'cip_template.md' or not re.match(r'^cip[0-9A-Fa-f]{4}(_[\w-]+)?\.md$', base_name):
            continue
        cid = base_name.replace('.md', '')
        if code.startswith(('A', 'R')):
            unlocked.append(cid)
        elif code.startswith('M'):
            new_text, nc = run_command(['git', 'show', f'{local_ref}:{path}'])
            old_text, oc = run_command(['git', 'show', f'{base.strip()}:{path}'])
            if nc == 0 and normalize_status(_frontmatter_status(new_text) or '') == 'accepted':
                old_status = normalize_status(_frontmatter_status(old_text) or '') if oc == 0 else ''
                if old_status != 'accepted':
                    unlocked.append(cid)
    return sorted(set(unlocked))


def annotate_cip_branches(cips_info: Dict[str, Any]) -> None:
    """Add local git facts about declared CIP work branches (CIP-001C). Never touches the network.

    Sets ``cips_info['branch_context']`` to the current and default branch,
    ``cips_info['unpushed_cip_locks']`` to CIP ids added or accepted locally on the
    default branch but not yet on ``origin/<default>``, and on each
    Accepted / In Progress CIP that declares ``branch``:

    - ``branch_exists``: whether the branch exists locally
    - ``branch_status``: the CIP's status as committed on that branch, when it is not checked out here
    - ``worktree``: path of a worktree that has the branch checked out, if any
    """
    current, code = run_command(['git', 'branch', '--show-current'])
    current = current.strip() if code == 0 and current.strip() else None
    default_branch = detect_default_branch()
    cips_info['branch_context'] = {'current': current, 'default': default_branch}
    cips_info['unpushed_cip_locks'] = _unpushed_cip_locks(default_branch)

    active = [c for status in ('accepted', 'in_progress')
              for c in cips_info.get('by_status', {}).get(status, []) if c.get('branch')]
    if not active:
        return
    local = _git_local_branches()
    worktrees = _git_worktrees_by_branch()
    for cip in active:
        branch = cip['branch']
        cip['branch_exists'] = branch in local
        if branch in worktrees:
            cip['worktree'] = worktrees[branch]
        if cip['branch_exists'] and branch != current:
            text, show_code = run_command(['git', 'show', f'refs/heads/{branch}:cip/{cip["id"]}.md'])
            if show_code == 0:
                status = _frontmatter_status(text)
                if status:
                    cip['branch_status'] = status


def _cip_branch_suffix(cip: Dict[str, Any]) -> str:
    if not cip.get('branch'):
        return ''
    details = [f"branch: {cip['branch']}"]
    if cip.get('branch_status'):
        details.append(f"{cip['branch_status']} on branch")
    if cip.get('worktree'):
        details.append(f"worktree: {cip['worktree']}")
    return f"  [{'; '.join(details)}]"


def _cip_branch_steps(cips_info: Dict[str, Any]) -> List[str]:
    """Next steps pointing at declared CIP work branches and unpushed CIP locks."""
    steps = []
    context = cips_info.get('branch_context') or {}
    default_branch = context.get('default') or 'main'
    unlocked = cips_info.get('unpushed_cip_locks') or []
    if unlocked:
        ids = ', '.join(unlocked)
        steps.append(
            f"Unpushed CIP commit(s) on {default_branch} ({ids}): "
            f"numbers are not locked until pushed to origin/{default_branch}"
        )

    current = context.get('current')
    if not current:
        return steps
    by_status = cips_info.get('by_status', {})
    elsewhere = [c for status in ('accepted', 'in_progress') for c in by_status.get(status, [])
                 if c.get('branch') and c['branch'] != current]
    if not elsewhere:
        return steps
    if current == context.get('default'):
        branches = ', '.join(c['branch'] for c in elsewhere)
        steps.append(
            f"On {current}, accepted CIP files are landmarks; their living work is on: {branches}"
        )
    for cip in elsewhere:
        branch = cip['branch']
        if cip.get('worktree'):
            where = f"use its worktree at {cip['worktree']}"
        elif cip.get('branch_exists'):
            where = f"git switch {branch} (or add a worktree of it)"
        else:
            where = f"branch {branch} not found locally; fetch it, or create it from the acceptance commit"
        steps.append(f"Before working on CIP {cip['id']} ({cip['title']}): {where}")
    return steps


# CIP-001A: optional, read-only GitHub enrichment via the `gh` CLI.
GITHUB_CALL_BUDGET = 25
GITHUB_TITLE_WIDTH = 40
_GITHUB_FIELD_KINDS = (
    ('github_issues', 'issue'),
    ('github_prs', 'pr'),
    ('github_discussions', 'discussion'),
)
_GITHUB_KIND_LABELS = {'issue': 'issue', 'pr': 'PR', 'discussion': 'discussion'}
_GITHUB_DISCUSSION_QUERY = (
    'query($owner:String!,$name:String!,$number:Int!){'
    'repository(owner:$owner,name:$name){discussion(number:$number){number title closed}}}'
)
_validator_module = None


def _load_validator():
    """Load the sibling structure validator, which owns the GitHub field normalisation rules."""
    global _validator_module
    if _validator_module is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'validate_vibesafe_structure.py')
        spec = importlib.util.spec_from_file_location('_vibesafe_validator', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _validator_module = module
    return _validator_module


def github_refs(frontmatter: Optional[Dict[str, Any]]) -> Dict[str, List[int]]:
    """Return the non-empty ``github_*`` ID lists from frontmatter (legacy ``github_issue`` merged in)."""
    if not frontmatter or not any(k.startswith('github_') for k in frontmatter):
        return {}
    refs = _load_validator().normalize_github_refs(frontmatter)
    return {field: ids for field, ids in refs.items() if ids}


def github_repo_from_url(url: str) -> Optional[Dict[str, str]]:
    """Parse a git remote URL into ``{host, owner, name}`` when the host is GitHub or GitHub Enterprise."""
    match = re.match(
        r'^(?:[a-z+]+://)?(?:[^@/]+@)?([^/:]+)[:/]([^/]+)/([^/]+?)(?:\.git)?/?$',
        (url or '').strip(),
    )
    if not match:
        return None
    host, owner, name = match.groups()
    host = host.lower()
    if host != 'github.com' and not host.startswith('github.'):
        return None
    return {'host': host, 'owner': owner, 'name': name}


def github_eligible() -> Optional[Dict[str, str]]:
    """Return the origin repo when `gh` is installed, origin is on GitHub, and `gh` is authenticated."""
    if not shutil.which('gh'):
        return None
    url, rc = run_command(['git', 'remote', 'get-url', 'origin'])
    repo = github_repo_from_url(url) if rc == 0 else None
    if not repo:
        return None
    _, rc = run_command(['gh', 'auth', 'status', '--hostname', repo['host']])
    return repo if rc == 0 else None


class GitHubResolver:
    """Look up GitHub issues, PRs and discussions, cached per run and capped at ``budget`` `gh` calls."""

    def __init__(self, repo: Dict[str, str], budget: int = GITHUB_CALL_BUDGET):
        self.repo = repo
        self.budget = budget
        self.calls = 0
        self.skipped = 0
        self._cache: Dict[Tuple[str, int], Optional[Dict[str, Any]]] = {}

    @property
    def slug(self) -> str:
        prefix = '' if self.repo['host'] == 'github.com' else f"{self.repo['host']}/"
        return f"{prefix}{self.repo['owner']}/{self.repo['name']}"

    def gh_json(self, command: List[str]) -> Optional[Any]:
        """Run a `gh` command within budget and parse its JSON output; None on any failure."""
        if self.calls >= self.budget:
            self.skipped += 1
            return None
        self.calls += 1
        out, rc = run_command(command)
        if rc != 0:
            return None
        try:
            return json.loads(out)
        except (TypeError, ValueError):
            return None

    def _command(self, kind: str, number: int) -> Optional[List[str]]:
        if kind in ('issue', 'pr'):
            return ['gh', kind, 'view', str(number), '--repo', self.slug, '--json', 'number,title,state']
        if kind == 'discussion':
            return ['gh', 'api', 'graphql', '--hostname', self.repo['host'],
                    '-f', f'query={_GITHUB_DISCUSSION_QUERY}',
                    '-F', f"owner={self.repo['owner']}", '-F', f"name={self.repo['name']}",
                    '-F', f'number={number}', '--jq', '.data.repository.discussion']
        return None

    def view(self, kind: str, number: int) -> Optional[Dict[str, Any]]:
        """Return ``{kind, number, title, state}`` with a lower-case state, or None if unavailable."""
        key = (kind, number)
        if key in self._cache:
            return self._cache[key]
        command = self._command(kind, number)
        if command is None:
            return None
        skipped_before = self.skipped
        data = self.gh_json(command)
        if not isinstance(data, dict) or 'title' not in data:
            if self.skipped == skipped_before:
                self._cache[key] = None
            return None
        if kind == 'discussion':
            state = 'closed' if data.get('closed') else 'open'
        else:
            state = str(data.get('state', '')).lower()
        result = {'kind': kind, 'number': number, 'title': str(data['title']), 'state': state}
        self._cache[key] = result
        return result


def annotate_github(resolver: GitHubResolver, info: Dict[str, Any]) -> None:
    """Attach resolved ``github_state`` to every scanned entry in ``info['by_status']`` that has GitHub refs."""
    for entries in (info.get('by_status') or {}).values():
        for entry in entries:
            refs = entry.get('github')
            if not refs or 'github_state' in entry:
                continue
            states = []
            for field, kind in _GITHUB_FIELD_KINDS:
                for number in refs.get(field, []):
                    state = resolver.view(kind, number)
                    if state:
                        states.append(state)
            entry['github_state'] = states


def _github_suffix(entry: Dict[str, Any]) -> str:
    """Compact ``  — PR #16 merged "title"; issue #42 open "title"`` display for a scanned entry."""
    parts = []
    for item in entry.get('github_state') or []:
        title = item['title']
        if len(title) > GITHUB_TITLE_WIDTH:
            title = title[:GITHUB_TITLE_WIDTH - 1].rstrip() + '…'
        parts.append(f"{_GITHUB_KIND_LABELS[item['kind']]} #{item['number']} {item['state']} \"{title}\"")
    return f"  — {'; '.join(parts)}" if parts else ''


def _linked(entry: Dict[str, Any], kind: str, state: str) -> List[Dict[str, Any]]:
    return [s for s in entry.get('github_state') or [] if s['kind'] == kind and s['state'] == state]


def github_steps(cips_info: Dict[str, Any], backlog_info: Dict[str, Any]) -> List[str]:
    """Soft next steps from mismatches between VibeSafe status and linked GitHub state.

    Hints only: neither VibeSafe nor GitHub status is ever changed.
    """
    steps = []
    cips = (cips_info or {}).get('by_status') or {}
    for status in ('accepted', 'in_progress'):
        for cip in cips.get(status, []):
            open_prs = _linked(cip, 'pr', 'open')
            for pr in open_prs:
                steps.append(f"CIP {cip['id']} has open PR #{pr['number']} (\"{pr['title']}\"): review it; "
                             f"mark the CIP Implemented once the work is complete")
            merged = _linked(cip, 'pr', 'merged')
            if merged and not open_prs:
                numbers = ', '.join(f"#{pr['number']}" for pr in merged)
                steps.append(f"PR {numbers} for CIP {cip['id']} is merged but the CIP is still "
                             f"{status.replace('_', ' ').title()}: update its status if the implementation is done")

    tasks = (backlog_info or {}).get('by_status') or {}
    for status in ('completed', 'abandoned'):
        for task in tasks.get(status, []):
            for issue in _linked(task, 'issue', 'open'):
                steps.append(f"Backlog task {task['id']} is {status.title()} but issue #{issue['number']} is still open: "
                             f"close the issue or remove the link")
    for status in ('proposed', 'ready', 'in_progress'):
        for task in tasks.get(status, []):
            for issue in _linked(task, 'issue', 'closed'):
                steps.append(f"Issue #{issue['number']} is closed but backlog task {task['id']} is still "
                             f"{status.replace('_', ' ').title()}: check whether the task is done")
    return steps


GITHUB_GLANCE_LIMIT = 5
GITHUB_GLANCE_LABEL = 'vibesafe'


def github_glance(resolver: GitHubResolver, limit: int = GITHUB_GLANCE_LIMIT) -> Dict[str, Any]:
    """Open PRs plus open issues labelled ``vibesafe`` (when that label exists), at most ``limit`` each.

    Skipped when linked-item lookups have already used half the call budget.
    """
    if resolver.calls >= resolver.budget // 2:
        return {'skipped': True}
    base = ['--repo', resolver.slug, '--state', 'open', '--limit', str(limit)]
    prs = resolver.gh_json(['gh', 'pr', 'list', *base, '--json', 'number,title,headRefName,isDraft'])
    issues = resolver.gh_json(['gh', 'issue', 'list', *base, '--label', GITHUB_GLANCE_LABEL,
                               '--json', 'number,title'])
    return {
        'open_prs': prs if isinstance(prs, list) else [],
        'labelled_issues': issues if isinstance(issues, list) else [],
    }


def print_github_glance(glance: Dict[str, Any], slug: str, cips_info: Dict[str, Any]) -> None:
    """Print the compact repo glance, naming the CIP whose declared branch a PR comes from."""
    if not glance or glance.get('skipped'):
        return
    cip_by_branch = {cip['branch']: cip['id']
                     for entries in (cips_info.get('by_status') or {}).values()
                     for cip in entries if cip.get('branch')}
    print(f"{Colors.BOLD}GitHub ({slug}):{Colors.ENDC}")
    prs = glance.get('open_prs') or []
    print(f"  Open PRs: {len(prs)}" + (f" (showing up to {GITHUB_GLANCE_LIMIT})" if len(prs) >= GITHUB_GLANCE_LIMIT else ''))
    for pr in prs:
        notes = []
        if pr.get('isDraft'):
            notes.append('draft')
        if pr.get('headRefName') in cip_by_branch:
            notes.append(f"CIP {cip_by_branch[pr['headRefName']]}")
        note = f" ({', '.join(notes)})" if notes else ''
        print(f"    - #{pr['number']} {pr['title']}{note}")
    issues = glance.get('labelled_issues') or []
    if issues:
        print(f"  Open issues labelled '{GITHUB_GLANCE_LABEL}': {len(issues)}")
        for issue in issues:
            print(f"    - #{issue['number']} {issue['title']}")
    print("")


def _status_from_checklist(content: str) -> str:
    """Return the normalized status of the last ticked box in a CIP's ``## Status`` section.

    The CIP template ticks boxes cumulatively (Proposed, then Accepted, ...), so the last
    ticked box is the current status. Returns ``'unknown'`` when nothing is ticked.
    """
    section = re.search(r'^## Status\s*$(.*?)(?=^## |\Z)', content, re.DOTALL | re.MULTILINE)
    if not section:
        return 'unknown'
    ticked = re.findall(r'^\s*- \[x\] ([A-Za-z][A-Za-z ]*?)\s*(?:-|$)', section.group(1), re.MULTILINE | re.IGNORECASE)
    return normalize_status(ticked[-1]) if ticked else 'unknown'


def scan_coes() -> Dict[str, Any]:
    """Scan all CoE (Correction of Error) documents and collect their status (CIP-0016).

    Returns:
        Dictionary containing CoE status information, or empty dict if no coe/ directory.
    """
    coe_dir = 'coe'
    if not os.path.isdir(coe_dir):
        return {}

    coes_info: Dict[str, Any] = {
        'total': 0,
        'by_status': {
            'open': [],
            'analysed': [],
            'closed': [],
        },
        'without_frontmatter': [],
    }

    skip = {'README.md', 'coe_template.md'}
    for coe_file in sorted(glob.glob(f'{coe_dir}/*.md')):
        if os.path.basename(coe_file) in skip:
            continue

        coes_info['total'] += 1
        frontmatter = extract_frontmatter(coe_file)
        if not frontmatter:
            coes_info['without_frontmatter'].append({'file': coe_file})
            continue

        status = frontmatter.get('status', 'Open').lower()
        entry = {
            'id': frontmatter.get('id', os.path.basename(coe_file)),
            'title': frontmatter.get('title', 'Untitled'),
            'class': frontmatter.get('class', '?'),
            'owner': frontmatter.get('owner', ''),
            'file': coe_file,
        }
        refs = github_refs(frontmatter)
        if refs:
            entry['github'] = refs

        if status == 'open':
            coes_info['by_status']['open'].append(entry)
        elif status == 'analysed':
            coes_info['by_status']['analysed'].append(entry)
        else:
            coes_info['by_status']['closed'].append(entry)

    return coes_info


def scan_backlog() -> Dict[str, Any]:
    """Scan all backlog items and collect their status."""
    backlog_info = {
        'total': 0,
        'with_frontmatter': 0,
        'without_frontmatter': [],
        'by_priority': {
            'high': [],
            'medium': [],
            'low': []
        },
        'by_status': {
            'proposed': [],
            'ready': [],
            'in_progress': [],
            'completed': [],
            'abandoned': [],
            'superseded': []
        }
    }
    
    # Expected frontmatter keys for backlog items
    expected_keys = ['id', 'title', 'status', 'priority', 'created', 'last_updated']
    
    # Backlog directories to scan
    backlog_dirs = [
        'backlog/bugs/',
        'backlog/features/',
        'backlog/documentation/',
        'backlog/infrastructure/'
    ]
    
    for directory in backlog_dirs:
        if not os.path.exists(directory):
            continue
            
        for backlog_file in sorted(glob.glob(f'{directory}/*.md')):
            if 'task_template.md' in backlog_file:
                continue
                
            backlog_info['total'] += 1
            file_id = os.path.basename(backlog_file).replace('.md', '')
            
            frontmatter = extract_frontmatter(backlog_file)
            if frontmatter:
                backlog_info['with_frontmatter'] += 1
                status = normalize_status(frontmatter.get('status', 'unknown'))
                priority = frontmatter.get('priority', 'unknown').lower()
                
                item_info = {
                    'id': file_id,
                    'title': frontmatter.get('title', 'Untitled'),
                    'path': backlog_file
                }
                refs = github_refs(frontmatter)
                if refs:
                    item_info['github'] = refs
                
                # Add to priority lists (exclude completed and abandoned items)
                if priority in backlog_info['by_priority'] and status not in ['completed', 'abandoned']:
                    backlog_info['by_priority'][priority].append(item_info)
                
                # Add to status lists
                if status in backlog_info['by_status']:
                    backlog_info['by_status'][status].append(item_info)
            else:
                # Extract information from backlog item using regex if no frontmatter
                with open(backlog_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                title_match = re.search(r'# Task:\s*(.*)', content)
                title = title_match.group(1) if title_match else "Untitled"
                
                status_match = re.search(r'- \*\*Status\*\*:\s*(\w+)', content)
                status = normalize_status(status_match.group(1)) if status_match else "unknown"
                
                priority_match = re.search(r'- \*\*Priority\*\*:\s*(\w+)', content)
                priority = priority_match.group(1).lower() if priority_match else "unknown"
                
                item_info = {
                    'id': file_id,
                    'title': title,
                    'path': backlog_file,
                    'no_frontmatter': True
                }
                
                backlog_info['without_frontmatter'].append(item_info)
                
                # Add to priority lists even without frontmatter (exclude completed and abandoned items)
                if priority in backlog_info['by_priority'] and status not in ['completed', 'abandoned']:
                    backlog_info['by_priority'][priority].append(item_info)
                
                # Add to status lists even without frontmatter
                if status in backlog_info['by_status']:
                    backlog_info['by_status'][status].append(item_info)
    
    return backlog_info

def scan_requirements() -> Dict[str, Any]:
    """Scan the requirements directory and collect information."""
    requirements_info = {
        'has_framework': os.path.isdir('requirements'),
        'has_template': os.path.exists('requirements/requirement_template.md'),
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
    
    # Check if the requirements framework is present
    if not requirements_info['has_framework']:
        return requirements_info
    
    # Note: The old ai-requirements/ structure with patterns/prompts/etc. has been
    # simplified to just requirements/ with flat or optional categorization.
    # This scan function is kept for backwards compatibility but will be simplified
    # in future versions to just check for requirements/*.md files.
    
    return requirements_info

def calculate_days_since_closure(last_updated: str) -> Optional[int]:
    """Calculate days since a CIP was last updated (closed).
    
    Args:
        last_updated: Date string in YYYY-MM-DD format
        
    Returns:
        Number of days since closure, or None if date is invalid
    """
    if not last_updated:
        return None
    
    try:
        closed_date = datetime.strptime(last_updated, '%Y-%m-%d')
        today = datetime.now()
        delta = today - closed_date
        return delta.days
    except (ValueError, TypeError):
        return None

def get_closed_cips_needing_compression(cips_info: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Find closed CIPs without compressed: true metadata.
    
    Implements REQ-000E Triggers 1, 2, 5, 7:
    - Trigger 1: Detect closed CIPs without compressed: true
    - Trigger 2: Calculate days since closure
    - Trigger 5: List in main output
    - Trigger 7: Detect batch compression opportunities (3+ CIPs within 7 days)
    
    Args:
        cips_info: Dictionary containing CIP information from scan_cips()
        
    Returns:
        List of CIPs needing compression, sorted by priority and age
    """
    compression_candidates = []
    
    if not cips_info or 'by_status' not in cips_info:
        return compression_candidates
    
    closed_cips = cips_info.get('by_status', {}).get('closed', [])
    
    for cip in closed_cips:
        # Skip if already compressed
        if cip.get('compressed') is True:
            continue
        
        days_since_closure = calculate_days_since_closure(cip.get('last_updated', ''))
        
        compression_candidates.append({
            'id': cip.get('id', 'unknown'),
            'title': cip.get('title', 'Untitled'),
            'days_since_closure': days_since_closure,
            'priority': cip.get('priority', 'medium'),
            'no_frontmatter': cip.get('no_frontmatter', False)
        })
    
    # Sort by priority (high first) then by age (oldest first)
    priority_order = {'high': 0, 'medium': 1, 'low': 2, 'unknown': 3}
    compression_candidates.sort(
        key=lambda x: (
            priority_order.get(x['priority'], 3),
            -(x['days_since_closure'] if x['days_since_closure'] is not None else -1)
        )
    )
    
    return compression_candidates

def detect_batch_compression_opportunity(cips_info: Dict[str, Any]) -> bool:
    """Detect if 3+ CIPs closed within 7 days (batch compression opportunity).
    
    Implements REQ-000E Trigger 7.
    
    Args:
        cips_info: Dictionary containing CIP information from scan_cips()
        
    Returns:
        True if batch compression opportunity detected, False otherwise
    """
    if not cips_info or 'by_status' not in cips_info:
        return False
    
    closed_cips = cips_info.get('by_status', {}).get('closed', [])
    
    # Count CIPs closed within 7 days that aren't compressed
    recent_closures = []
    for cip in closed_cips:
        if cip.get('compressed') is True:
            continue
        
        days_since_closure = calculate_days_since_closure(cip.get('last_updated', ''))
        if days_since_closure is not None and days_since_closure <= 7:
            recent_closures.append(cip)
    
    return len(recent_closures) >= 3

def generate_compression_suggestions(cips_info: Dict[str, Any]) -> List[str]:
    """Generate compression suggestions for the 'Suggested Next Steps' section.
    
    Implements REQ-000E Triggers 1-8 and REQ-000F Trigger 4.
    
    Args:
        cips_info: Dictionary containing CIP information from scan_cips()
        
    Returns:
        List of formatted suggestion strings
    """
    suggestions = []
    
    candidates = get_closed_cips_needing_compression(cips_info)
    
    if not candidates:
        return suggestions
    
    # Load documentation specification (REQ-000F)
    doc_spec = load_documentation_spec()
    
    # Detect batch compression opportunity
    is_batch = detect_batch_compression_opportunity(cips_info)
    
    # Enrich candidates with type and target information
    for cip in candidates:
        # Find CIP file by ID
        cip_id = cip['id']
        cip_files = glob.glob(f"cip/*{cip_id}*.md")
        if cip_files:
            cip_path = cip_files[0]
            cip['cip_type'] = detect_cip_type(cip_path, cip)
            cip['target'] = get_compression_target(cip['cip_type'], doc_spec)
        else:
            # Fallback if file not found
            cip['cip_type'] = 'guides'
            cip['target'] = get_compression_target('guides', doc_spec)
    
    # Generate main suggestion
    if len(candidates) == 1:
        cip = candidates[0]
        days_str = f"{cip['days_since_closure']} days ago" if cip['days_since_closure'] is not None else "recently"
        priority_str = f"{cip['priority'].capitalize()} priority" if cip['priority'] != 'medium' else ""
        
        suggestion = f"Compress CIP-{cip['id']} into formal documentation"
        if days_str or priority_str:
            details = ", ".join(filter(None, [days_str, priority_str]))
            suggestion = f"{suggestion} ({details})"
        
        # Add target if available
        if cip['target']:
            suggestion += f"\n      → Compress to: {cip['target']} ({cip['cip_type']})"
        
        suggestions.append(suggestion)
    elif len(candidates) > 1:
        # Multiple CIPs need compression
        if is_batch:
            header = f"{Colors.YELLOW}Batch compression opportunity:{Colors.ENDC} {len(candidates)} CIPs closed within 7 days"
            if doc_spec:
                header += " (per .vibesafe/documentation.yml)"
            suggestions.append(header)
        else:
            suggestions.append(f"Compress {len(candidates)} closed CIPs into formal documentation:")
        
        # Group by target if we have doc spec
        if doc_spec:
            # Group CIPs by target
            by_target = {}
            for cip in candidates:
                target = cip['target'] or "docs/ (no specific target)"
                cip_type = cip['cip_type']
                if target not in by_target:
                    by_target[target] = {'type': cip_type, 'cips': []}
                by_target[target]['cips'].append(cip)
            
            # Show grouped by target (limit to first 3 targets)
            for idx, (target, info) in enumerate(list(by_target.items())[:3]):
                suggestions.append(f"   ")
                suggestions.append(f"   {info['type'].capitalize()} CIPs → {target}:")
                for cip in info['cips'][:2]:  # Show max 2 CIPs per target
                    days_str = f"{cip['days_since_closure']} days ago" if cip['days_since_closure'] is not None else "recently"
                    suggestions.append(f"     - CIP-{cip['id']}: {cip['title']} ({days_str})")
                if len(info['cips']) > 2:
                    suggestions.append(f"     ... and {len(info['cips']) - 2} more")
            
            if len(by_target) > 3:
                remaining_cips = sum(len(info['cips']) for target, info in list(by_target.items())[3:])
                suggestions.append(f"   ... and {remaining_cips} more CIPs across {len(by_target) - 3} targets")
        else:
            # No doc spec - show flat list (original behavior)
            for cip in candidates[:3]:
                days_str = f"{cip['days_since_closure']} days ago" if cip['days_since_closure'] is not None else "recently"
                priority_str = f", {cip['priority'].capitalize()} priority" if cip['priority'] != 'medium' else ""
                
                suggestions.append(f"   - CIP-{cip['id']}: {cip['title']} ({days_str}{priority_str})")
            
            if len(candidates) > 3:
                suggestions.append(f"   ... and {len(candidates) - 3} more")
        
        suggestions.append(f"   {Colors.BLUE}Use template:{Colors.ENDC} templates/compression_checklist.md")
        suggestions.append(f"   {Colors.BLUE}Or run:{Colors.ENDC} ./whats-next --compression-check")
    
    return suggestions

def generate_documentation_spec_prompts(cips_info: Dict[str, Any]) -> List[str]:
    """Generate prompts related to documentation specification.
    
    Suggests creating .vibesafe/documentation.yml when:
    - Compression is needed but no spec exists (Trigger 1 & 6)
    - Documentation structure may have changed (Trigger 5)
    
    Args:
        cips_info: Dictionary containing CIP information from scan_cips()
        
    Returns:
        List of formatted suggestion strings
    """
    prompts = []
    
    # Check if documentation specification exists
    doc_spec = load_documentation_spec()
    
    # Get compression candidates
    candidates = get_closed_cips_needing_compression(cips_info)
    has_compression_candidates = len(candidates) > 0
    
    # Trigger 1 & 6: No spec exists but compression is needed
    if not doc_spec and has_compression_candidates:
        prompts.append("")
        prompts.append(f"{Colors.YELLOW}ℹ️  No documentation specification found{Colors.ENDC}")
        prompts.append(f"   → Create .vibesafe/documentation.yml to define compression targets")
        
        # Check for compression guide (generic, works for any project)
        possible_guides = [
            'docs/source/compression-guide.md',
            'docs/compression-guide.md',
            'docs/compression.md',
        ]
        guide_found = None
        for guide in possible_guides:
            if os.path.exists(guide):
                guide_found = guide
                break
        
        if guide_found:
            prompts.append(f"   → See: {Colors.BLUE}{guide_found}{Colors.ENDC} for guidance")
        else:
            prompts.append(f"   → Define: system (sphinx-myst/sphinx/mkdocs/markdown), targets (infrastructure/feature/process)")
        
        prompts.append(f"   → Run: {Colors.BLUE}whats-next --show-doc-spec{Colors.ENDC} (once created)")
    
    # Trigger 5: Spec exists, but docs directory has new files (potential structure change)
    # This is a "nice to have" check - only warn if we detect potential misalignment
    if doc_spec and has_compression_candidates:
        # Check if any doc files exist that aren't in the spec
        doc_system = doc_spec.get('documentation', {}).get('system', 'unknown')
        source_dir = doc_spec.get('documentation', {}).get('source_dir', 'docs/source')
        
        # Quick heuristic: Check if docs directory has more .md files than expected
        # (This is not exhaustive, just a helpful hint)
        if os.path.exists(source_dir):
            md_files = list(Path(source_dir).glob('*.md'))
            targets = doc_spec.get('documentation', {}).get('targets', {})
            
            # If we have many md files but only a few targets defined, suggest review
            if len(md_files) > len(targets) + 3:  # +3 for index, getting started, etc.
                prompts.append("")
                prompts.append(f"{Colors.BLUE}ℹ️  Documentation structure may have changed{Colors.ENDC}")
                prompts.append(f"   → Review .vibesafe/documentation.yml")
                prompts.append(f"   → New doc files: {len(md_files)} in {source_dir}")
                prompts.append(f"   → Targets defined: {len(targets)}")
    
    return prompts

def detect_codebase() -> bool:
    """Detect if there's a codebase (source code files) in the project.
    
    Excludes VibeSafe system files and common non-code directories.
    """
    source_extensions = {'.py', '.js', '.ts', '.jsx', '.tsx', '.go', '.rs', '.java', 
                        '.c', '.cpp', '.h', '.hpp', '.rb', '.php', '.swift', '.kt'}
    
    # VibeSafe system directories and other directories to exclude
    exclude_dirs = {
        'scripts',  # VibeSafe system scripts
        'templates',  # VibeSafe templates
        '.venv', '.venv-vibesafe',  # Virtual environments
        'node_modules', '__pycache__', '.git',  # Dependencies and system
        'venv', 'env',  # Other common venv names
        'cip', 'backlog', 'tenets', 'requirements',  # VibeSafe components
        'docs', 'doc', 'documentation',  # Documentation
        '.cursor', '.vscode', '.idea',  # IDE directories
    }
    
    # Check common source directories first
    source_dirs = ['src', 'lib', 'app', 'pkg', 'internal', 'core']
    
    for dir_name in source_dirs:
        dir_path = Path(dir_name)
        if dir_path.exists() and dir_path.is_dir():
            for file in dir_path.rglob('*'):
                if file.suffix in source_extensions:
                    return True
    
    # Also check for Python packages in root or one level deep (e.g., myproject/myproject/)
    # This catches cases where the package is organized as: myproject/myproject/__init__.py
    root = Path('.')
    
    # Check root-level Python files (but not VibeSafe scripts)
    for file in root.glob('*.py'):
        if file.is_file() and file.name not in {'setup.py', 'conftest.py'}:
            return True
    
    # Check directories in root that might be Python packages or other source directories
    for item in root.iterdir():
        if item.is_dir() and item.name not in exclude_dirs and not item.name.startswith('.'):
            # Check if this directory has source files
            for file in item.rglob('*'):
                # Skip excluded subdirectories
                if any(excluded in file.parts for excluded in exclude_dirs):
                    continue
                if file.suffix in source_extensions:
                    return True
    
    return False


def detect_component(component_dir: str) -> bool:
    """Detect if a VibeSafe component exists with user content (not just templates)."""
    dir_path = Path(component_dir)
    
    if not dir_path.exists():
        return False
    
    # Template and system files to ignore
    system_files = {
        'README.md', 'readme.md',
        'task_template.md', 'cip_template.md', 'tenet_template.md', 'requirement_template.md',
        'combine_tenets.py', 'update_index.py',
        'index.md',  # Auto-generated
    }
    
    # Check for user content files
    for file in dir_path.rglob('*.md'):
        if file.name not in system_files and 'vibesafe' not in str(file.parent):
            return True
    
    return False


def detect_gaps() -> Dict[str, bool]:
    """Detect missing VibeSafe components."""
    return {
        'has_codebase': detect_codebase(),
        'has_tenets': detect_component('tenets'),
        'has_requirements': detect_component('requirements'),
        'has_cips': detect_component('cip'),
        'has_backlog': detect_component('backlog')
    }


def generate_ai_prompts(gaps: Dict[str, bool]) -> List[Dict[str, str]]:
    """Generate AI prompts based on detected gaps."""
    prompts = []
    
    # Priority 1: Tenets (foundation)
    if gaps['has_codebase'] and not gaps['has_tenets']:
        prompts.append({
            'type': 'create_tenets',
            'priority': 'high',
            'title': '📋 Create 3-5 tenets to capture your project\'s guiding principles',
            'prompt': '''Analyze this codebase and suggest 3-5 foundational tenets that capture
the project's design philosophy, architecture decisions, and priorities.

Look for:
- Recurring patterns in code organization
- Architectural decisions (e.g., modularity, separation of concerns)
- Design philosophy evident in code structure
- Trade-offs made (e.g., simplicity vs. features, performance vs. maintainability)
- User experience priorities

For each tenet, provide:
1. Title (short, memorable phrase)
2. Description (1-2 paragraphs explaining the principle)
3. Quote (one sentence that captures the essence)
4. Examples from the codebase
5. Counter-examples (what this tenet avoids)

Output format: tenets/[kebab-case-name].md with YAML frontmatter
(Use the template at tenets/tenet_template.md)

Once created, run ./whats-next again for next steps.'''
        })
    
    # Priority 2: Requirements (extracted from CIPs if they exist)
    elif gaps['has_tenets'] and gaps['has_cips'] and not gaps['has_requirements']:
        prompts.append({
            'type': 'extract_requirements',
            'priority': 'high',
            'title': '📋 Extract requirements (WHAT) from existing CIPs (HOW)',
            'prompt': '''Extract requirements from existing CIPs to establish WHAT needs to be achieved.

For each CIP, identify:
- What problem does it solve?
- What outcome is desired?
- What should be true after implementation?
- Which tenets does this support? (WHY)

Output format: requirements/req[XXXX]_short-name.md with YAML frontmatter
- Use hexadecimal numbering (req0001, req0002, ..., req000A, etc.)
- Link requirements back to tenets using related_tenets field
- Focus on desired outcomes (WHAT), not implementation (HOW)

After creating requirements:
- Update existing CIPs to reference the new requirements (related_requirements field)
- Run ./scripts/validate_vibesafe_structure.py --fix-links to fix any linking issues
- Run ./whats-next again for next steps'''
        })
    
    # Priority 3: CIPs (if requirements exist but no CIPs)
    elif gaps['has_requirements'] and not gaps['has_cips']:
        prompts.append({
            'type': 'create_cips',
            'priority': 'medium',
            'title': '📋 Create CIPs to design HOW to implement requirements',
            'prompt': '''Create CIPs (Code Improvement Proposals) to design HOW to implement requirements.

For each high-priority requirement:
- Design the implementation approach
- Identify affected components
- Plan the changes needed
- Consider trade-offs and alternatives

Output format: cip/cip[XXXX]_short-name.md with YAML frontmatter
- Use hexadecimal numbering (cip0001, cip0002, ..., cip000A, etc.)
- Link CIPs to requirements using related_requirements field
- Include: Description, Motivation, Implementation, Status

After creating CIPs:
- Run ./whats-next again for next steps'''
        })
    
    # Priority 4: Backlog (if CIPs exist but no backlog)
    elif gaps['has_cips'] and not gaps['has_backlog']:
        prompts.append({
            'type': 'create_backlog',
            'priority': 'medium',
            'title': '📋 Break down CIPs into actionable backlog tasks',
            'prompt': '''Break down CIPs into concrete backlog tasks.

For each CIP:
- Identify specific implementation steps
- Create tasks for each step
- Set priorities based on dependencies
- Link tasks to CIPs

Output format: backlog/[category]/YYYY-MM-DD_short-name.md with YAML frontmatter
- Categories: features, bugs, documentation, infrastructure
- Use today's date for new tasks
- Link backlog items to CIPs using related_cips field

After creating backlog:
- Run ./whats-next again to see task priorities'''
        })
    
    # Edge case: No components at all
    elif not any([gaps['has_tenets'], gaps['has_requirements'], gaps['has_cips'], gaps['has_backlog']]):
        if gaps['has_codebase']:
            prompts.append({
                'type': 'bootstrap_all',
                'priority': 'high',
                'title': '📋 Bootstrap VibeSafe: Start with tenets',
                'prompt': '''Your project has code but no VibeSafe components yet. Let's bootstrap!

Start by creating 3-5 tenets that capture your project's guiding principles.
(See the create_tenets prompt above for detailed guidance)

Recommended order:
1. Tenets (WHY) - Guiding principles
2. Requirements (WHAT) - Desired outcomes
3. CIPs (HOW) - Implementation plans
4. Backlog (DOING) - Concrete tasks'''
            })
    
    return prompts


def check_tenet_status(review_period_days: int = 180) -> Dict[str, Any]:
    """Check the status of project tenets.
    
    Args:
        review_period_days: Number of days after which tenets should be reviewed (default: 180 = 6 months)
    
    Returns:
        Dictionary containing tenet status information:
        - status: 'missing', 'empty', or 'exists'
        - count: Number of project tenets found
        - oldest_modification: Timestamp of oldest modification
        - newest_modification: Timestamp of newest modification
        - days_since_modification: Days since last modification
        - needs_review: Boolean indicating if review is recommended
        - files: List of tenet file paths
    """
    tenets_dir = Path("tenets")
    
    # Check if tenets directory exists
    if not tenets_dir.exists():
        return {
            "status": "missing",
            "message": "No tenets directory found",
            "count": 0,
            "needs_review": False
        }
    
    # Find project-specific tenet files (not VibeSafe system files)
    project_tenets = []
    system_files = ["README.md", "tenet_template.md", "combine_tenets.py", 
                    "vibesafe-tenets.md", "vibesafe-tenets.yaml"]
    
    for file in tenets_dir.rglob("*.md"):
        # Skip system files and files in vibesafe subdirectory
        if file.name not in system_files and "vibesafe" not in str(file.parent):
            project_tenets.append(file)
    
    if not project_tenets:
        return {
            "status": "empty",
            "message": "Tenets directory exists but no project tenets found",
            "count": 0,
            "needs_review": False
        }
    
    # Check age of tenets
    oldest_modification = None
    newest_modification = None
    
    for tenet in project_tenets:
        try:
            mtime = tenet.stat().st_mtime
            if oldest_modification is None or mtime < oldest_modification:
                oldest_modification = mtime
            if newest_modification is None or mtime > newest_modification:
                newest_modification = mtime
        except OSError:
            continue
    
    # Calculate days since last modification
    days_since_modification = None
    needs_review = False
    if newest_modification:
        days_since_modification = (datetime.now().timestamp() - newest_modification) / (60 * 60 * 24)
        needs_review = days_since_modification > review_period_days
    
    return {
        "status": "exists",
        "count": len(project_tenets),
        "oldest_modification": oldest_modification,
        "newest_modification": newest_modification,
        "days_since_modification": days_since_modification,
        "needs_review": needs_review,
        "review_period_days": review_period_days,
        "files": [str(f.relative_to(tenets_dir)) for f in project_tenets]
    }


TENET_STATUS_NAMES = {'active': 'Active', 'under review': 'Under Review', 'archived': 'Archived'}
REQUIREMENT_STATUS_NAMES = {
    'proposed': 'Proposed', 'ready': 'Ready', 'in progress': 'In Progress', 'implemented': 'Implemented',
    'validated': 'Validated', 'deferred': 'Deferred', 'rejected': 'Rejected',
}
UNADDRESSED_REQUIREMENT_STATUSES = ('Proposed', 'Ready')
REQUIREMENT_STALE_DAYS = 90
SUMMARY_STEP_LIMIT = 3


def _canonical_status(value: Any, names: Dict[str, str], default: str) -> str:
    raw = str(value or default).strip()
    return names.get(raw.lower().replace('_', ' ').replace('-', ' '), raw)


def _as_list(value: Any) -> List[Any]:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _requirement_id(value: Any) -> str:
    """Normalise ``0002``, ``REQ-0002``, ``req0002_name`` or ``2`` to the four-digit form ``0002``."""
    text = str(value).strip()
    match = re.match(r'^(?:req)?-?([0-9A-Fa-f]{1,4})(?:_.*)?$', text, re.IGNORECASE)
    return match.group(1).upper().zfill(4) if match else text


def _requirement_records(root_dir: str) -> List[Dict[str, Any]]:
    validator = _load_validator()
    records = []
    for path in validator.find_component_files(root_dir, 'requirement'):
        frontmatter = validator.extract_frontmatter(path) or {}
        records.append({
            'id': _requirement_id(frontmatter.get('id') or Path(path).stem),
            'title': str(frontmatter.get('title') or Path(path).stem),
            'status': _canonical_status(frontmatter.get('status'), REQUIREMENT_STATUS_NAMES, 'Proposed'),
            'created': frontmatter.get('created'),
            'related_tenets': [str(t).strip() for t in _as_list(frontmatter.get('related_tenets'))],
        })
    return sorted(records, key=lambda r: r['id'])


def tenet_health(root_dir: str = '.', today=None) -> Optional[Dict[str, Any]]:
    """Summarise tenets from their frontmatter: status counts, overdue reviews, conflicts and usage.

    Review dates and conflict pairs come from the structure validator, so both tools agree on them.
    Returns None when the project has no tenet files.
    """
    validator = _load_validator()
    records = validator.tenet_records(root_dir)
    if not records:
        return None
    today = today or datetime.now().date()

    by_status: Dict[str, int] = {}
    overdue, under_review, live = [], [], []
    for tenet_id, (_, frontmatter) in sorted(records.items()):
        status = _canonical_status(frontmatter.get('status'), TENET_STATUS_NAMES, 'Active')
        by_status[status] = by_status.get(status, 0) + 1
        if status == 'Archived':
            continue
        live.append(tenet_id)
        if status == 'Under Review':
            under_review.append(tenet_id)
        due = validator.tenet_review_due(frontmatter)
        if due and due < today:
            overdue.append({'id': tenet_id, 'due': due.isoformat(), 'last_reviewed': str(frontmatter.get('last_reviewed'))})

    usage: Dict[str, List[str]] = {tenet_id: [] for tenet_id in live}
    if os.path.isdir(os.path.join(root_dir, 'requirements')):
        for requirement in _requirement_records(root_dir):
            for tenet_id in requirement['related_tenets']:
                if tenet_id in usage:
                    usage[tenet_id].append(requirement['id'])

    return {
        'total': len(records),
        'by_status': by_status,
        'overdue': overdue,
        'under_review': under_review,
        'conflicts': validator.tenet_conflict_pairs(root_dir),
        'usage': usage,
        'unused': [tenet_id for tenet_id, cited in usage.items() if not cited],
    }


def requirement_coverage(root_dir: str = '.', today=None) -> Optional[Dict[str, Any]]:
    """Summarise requirements: status counts, the oldest unaddressed one, and Ready ones no CIP covers.

    "Unaddressed" means Proposed or Ready and listed in no CIP's ``related_requirements``;
    age is measured from ``created``.
    Returns None when the project has no requirement files.
    """
    requirements = _requirement_records(root_dir)
    if not requirements:
        return None
    today = today or datetime.now().date()
    validator = _load_validator()

    covered = set()
    for path in validator.find_component_files(root_dir, 'cip'):
        frontmatter = validator.extract_frontmatter(path) or {}
        covered.update(_requirement_id(r) for r in _as_list(frontmatter.get('related_requirements')))

    by_status: Dict[str, int] = {}
    unaddressed = []
    for requirement in requirements:
        by_status[requirement['status']] = by_status.get(requirement['status'], 0) + 1
        created = validator._as_date(requirement['created']) if requirement['created'] else None
        requirement['age_days'] = (today - created).days if created else None
        if requirement['status'] in UNADDRESSED_REQUIREMENT_STATUSES and requirement['id'] not in covered:
            unaddressed.append(requirement)

    dated = sorted((r for r in unaddressed if r['age_days'] is not None), key=lambda r: -r['age_days'])
    return {
        'total': len(requirements),
        'by_status': by_status,
        'oldest_unaddressed': dated[0] if dated else None,
        'ready_uncovered': [r for r in requirements if r['status'] == 'Ready' and r['id'] not in covered],
        'stale': sorted((r for r in dated if r['age_days'] > REQUIREMENT_STALE_DAYS), key=lambda r: r['id']),
    }


def tenet_health_steps(health: Optional[Dict[str, Any]]) -> List[str]:
    """Next steps for overdue tenet reviews (with their declared conflicts) and unfinished reviews."""
    if not health:
        return []
    steps = []
    for tenet in health['overdue'][:SUMMARY_STEP_LIMIT]:
        others = [b if a == tenet['id'] else a for a, b in health['conflicts'] if tenet['id'] in (a, b)]
        conflicts = "; check its declared conflict with " + ", ".join(f"'{o}'" for o in others) if others else ""
        steps.append(
            f"Review tenet '{tenet['id']}' (due {tenet['due']}){conflicts}, then update last_reviewed "
            f"(see tenets/README.md#reviewing-tenets)"
        )
    for tenet_id in health['under_review'][:SUMMARY_STEP_LIMIT]:
        steps.append(f"Conclude the review of tenet '{tenet_id}': set its status back to Active, or to Archived")
    return steps


def requirement_coverage_steps(coverage: Optional[Dict[str, Any]]) -> List[str]:
    """Next steps for Ready requirements with no CIP and requirements left unaddressed for too long."""
    if not coverage:
        return []
    steps = []
    uncovered = {r['id'] for r in coverage['ready_uncovered']}
    for requirement in coverage['ready_uncovered'][:SUMMARY_STEP_LIMIT]:
        steps.append(
            f"Write a CIP for Ready requirement REQ-{requirement['id']} ({requirement['title']}): "
            f"no CIP lists it in related_requirements"
        )
    stale = [r for r in coverage['stale'] if r['id'] not in uncovered]
    for requirement in stale[:SUMMARY_STEP_LIMIT]:
        steps.append(
            f"REQ-{requirement['id']} ({requirement['title']}) has been {requirement['status']} for "
            f"{requirement['age_days']} days: refine it, or set it to Deferred or Rejected"
        )
    return steps


def print_tenet_health(health: Optional[Dict[str, Any]]) -> None:
    print(f"{Colors.BOLD}Tenets:{Colors.ENDC}")
    if not health:
        print(f"  {Colors.YELLOW}No tenets found{Colors.ENDC}\n")
        return
    print(f"  Total: {health['total']}")
    for status, count in health['by_status'].items():
        print(f"  {status}: {count}")
    if health['overdue']:
        overdue = ", ".join(f"{t['id']} (due {t['due']})" for t in health['overdue'])
        print(f"  {Colors.YELLOW}Overdue for review:{Colors.ENDC} {overdue}")
    if health['conflicts']:
        print(f"  Declared conflicts: {', '.join(f'{a} <-> {b}' for a, b in health['conflicts'])}")
    if health['unused']:
        print(f"  Not cited by any requirement: {', '.join(health['unused'])}")
    print("")


def print_requirement_coverage(coverage: Optional[Dict[str, Any]]) -> None:
    print(f"{Colors.BOLD}Requirements:{Colors.ENDC}")
    if not coverage:
        print(f"  {Colors.YELLOW}No requirements found{Colors.ENDC}\n")
        return
    print(f"  Total: {coverage['total']}")
    for status, count in coverage['by_status'].items():
        print(f"  {status}: {count}")
    oldest = coverage['oldest_unaddressed']
    if oldest:
        print(f"  Oldest unaddressed: REQ-{oldest['id']} ({oldest['status']}, {oldest['age_days']} days)")
    if coverage['ready_uncovered']:
        print(f"  {Colors.YELLOW}Ready without a CIP:{Colors.ENDC} {len(coverage['ready_uncovered'])}")
        for requirement in coverage['ready_uncovered']:
            print(f"    - REQ-{requirement['id']}: {requirement['title']}")
    print("")


def run_validation() -> Dict[str, Any]:
    """Run VibeSafe structure validation and return summary.
    
    Returns:
        dict: Validation results with keys:
            - error_count: Number of validation errors
            - warning_count: Number of validation warnings
            - has_issues: True if errors or warnings found
            - exit_code: Validator exit code
            - error: Error message if validation failed to run
    """
    # Get the script directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    validator_path = os.path.join(script_dir, 'validate_vibesafe_structure.py')
    
    # Check if validator exists
    if not os.path.exists(validator_path):
        return {'error': 'Validator script not found'}
    
    try:
        # Run validator with no-color flag
        result = subprocess.run(
            [sys.executable, validator_path, '--no-color'],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        output = result.stdout + result.stderr
        
        # Parse output for error and warning counts
        error_match = re.search(r'ERRORS \((\d+)\)', output)
        warning_match = re.search(r'WARNINGS \((\d+)\)', output)
        
        error_count = int(error_match.group(1)) if error_match else 0
        warning_count = int(warning_match.group(1)) if warning_match else 0
        
        return {
            'error_count': error_count,
            'warning_count': warning_count,
            'has_issues': error_count > 0 or warning_count > 0,
            'exit_code': result.returncode
        }
    except subprocess.TimeoutExpired:
        return {'error': 'Validation timed out'}
    except Exception as e:
        return {'error': str(e)}


def generate_next_steps(git_info: Dict[str, Any], cips_info: Dict[str, Any], 
                         backlog_info: Dict[str, Any], requirements_info: Dict[str, Any],
                         tenet_info: Dict[str, Any] = None,
                         validation_info: Dict[str, Any] = None,
                         gaps_info: Dict[str, Any] = None,
                         local_mod=None,
                         context: Dict[str, Any] = None,
                         tenet_health: Optional[Dict[str, Any]] = None,
                         requirement_coverage: Optional[Dict[str, Any]] = None) -> List[str]:
    """Generate suggested next steps based on the project state."""
    next_steps = []

    # Governance drift checks based on git working tree (high-signal early warning)
    next_steps.extend(detect_governance_drift(git_info))
    
    # Add validation issues as highest priority if present
    if validation_info and not validation_info.get('error'):
        if validation_info.get('error_count', 0) > 0:
            next_steps.append(
                f"{Colors.RED}Fix {validation_info['error_count']} validation error(s):{Colors.ENDC} "
                f"./scripts/validate_vibesafe_structure.py --fix --fix-links"
            )
        elif validation_info.get('warning_count', 0) > 0:
            next_steps.append(
                f"{Colors.YELLOW}Address {validation_info['warning_count']} validation warning(s):{Colors.ENDC} "
                f"./scripts/validate_vibesafe_structure.py"
            )
    
    # Add gap detection and AI-assisted prompts
    if gaps_info and gaps_info.get('prompts'):
        for prompt_info in gaps_info['prompts']:
            # Format the prompt nicely
            title = prompt_info['title']
            prompt_text = prompt_info['prompt']
            
            # Add title
            next_steps.append(f"\n{Colors.BLUE}{title}{Colors.ENDC}")
            
            # Add prompt with indentation
            prompt_lines = prompt_text.strip().split('\n')
            next_steps.append(f"\n{Colors.YELLOW}   AI Prompt:{Colors.ENDC}")
            for line in prompt_lines[:10]:  # Show first 10 lines
                next_steps.append(f"   {line}")
            if len(prompt_lines) > 10:
                next_steps.append(f"   ... ({len(prompt_lines) - 10} more lines)")
            next_steps.append("")  # Empty line for spacing
    
    # Add suggestion to create/review tenets if needed (legacy, now handled by gaps)
    if tenet_info and not gaps_info:
        if tenet_info.get('status') == 'missing':
            next_steps.append("Create tenets directory and define your project's guiding principles")
        elif tenet_info.get('status') == 'empty':
            next_steps.append("Create your first project tenet to document guiding principles")
        elif tenet_info.get('needs_review') and not tenet_health:
            next_steps.append("Review and update project tenets to reflect current practices")
    next_steps.extend(tenet_health_steps(tenet_health))
    next_steps.extend(requirement_coverage_steps(requirement_coverage))
    
    # Add suggestion to create requirements framework if missing
    if not requirements_info.get('has_framework'):
        next_steps.append(
            "Create requirements directory: mkdir -p requirements"
        )
    # Check if there are actual requirement files (not just templates/README)
    # Use scan to count actual requirement files
    elif requirements_info.get('has_framework'):
        req_count = len([f for f in Path('requirements').glob('req*.md')])
        if req_count == 0:
            next_steps.append(
                "Create first requirement (WHAT): Define what needs to be built before planning how (CIP)"
            )
    
    # Periodic housekeeping suggestion (only if no active work items)
    # Only suggest requirements review if there are proposed CIPs that lack requirements
    # This is a lower-priority housekeeping task, not a primary action item
    
    # Check for missing frontmatter
    if cips_info and cips_info.get('without_frontmatter'):
        next_steps.append(f"Add YAML frontmatter to {len(cips_info['without_frontmatter'])} CIP files")
    
    if backlog_info and backlog_info.get('without_frontmatter'):
        next_steps.append(f"Add YAML frontmatter to {len(backlog_info['without_frontmatter'])} backlog items")
    
    # Add compression suggestions (REQ-000E Triggers 1-8)
    compression_suggestions = generate_compression_suggestions(cips_info)
    next_steps.extend(compression_suggestions)

    # CoE suggestions (CIP-0016): flag open/analysed CoEs as high-priority next steps
    coes_info = scan_coes()
    if coes_info:
        for coe in coes_info['by_status']['open']:
            next_steps.insert(0,
                f"{Colors.RED}Open CoE (Class {coe['class']}):{Colors.ENDC} "
                f"{coe['title']} — create follow-up outputs and move to Analysed\n"
                f"      → {coe['file']}"
            )
        for coe in coes_info['by_status']['analysed']:
            next_steps.append(
                f"Close CoE once follow-ups are implemented: {coe['title']}\n"
                f"      → {coe['file']}"
            )

    # Add documentation specification prompts (REQ-000F Triggers 1, 5, 6)
    doc_spec_prompts = generate_documentation_spec_prompts(cips_info)
    next_steps.extend(doc_spec_prompts)
    
    # Requirements process recommendations
    if requirements_info.get('has_framework'):
        # Check for in-progress backlog items that are explicitly linked to requirements
        # Only suggest if they have related_requirements field populated
        requirements_related_items = []
        if backlog_info and backlog_info.get('by_status') and backlog_info['by_status'].get('in_progress'):
            for item in backlog_info['by_status']['in_progress']:
                # Check if item has explicit requirement links (not just keyword matching)
                if item.get('related_requirements') and len(item.get('related_requirements', [])) > 0:
                    requirements_related_items.append(item)
                    
        # If requirements-related items are in progress
        if requirements_related_items:
            item = requirements_related_items[0]
            next_steps.append(f"Continue implementation: {item['title']} (linked to requirements)")
            next_steps.append(f"Verify implementation against requirements: {', '.join(item['related_requirements'])}")
            
        # Check for CIPs that might actually be requirements (WHAT vs HOW detection)
        # Heuristic: CIPs describing "what should be" rather than "how to build"
        potential_requirement_cips = []
        if cips_info and cips_info.get('by_status') and cips_info['by_status'].get('proposed'):
            for cip in cips_info['by_status']['proposed']:
                # Simple heuristic: if CIP has very few implementation details,
                # it might be describing WHAT (requirement) not HOW (implementation)
                # In a full implementation, this could parse the CIP content
                # For now, we just flag that this should be reviewed
                potential_requirement_cips.append(cip)
        
        # Suggest reviewing proposed CIPs (not "gathering requirements" - that's backwards!)
        if cips_info and cips_info.get('by_status') and cips_info['by_status'].get('proposed'):
            proposed_cips = cips_info['by_status']['proposed']
            if proposed_cips:
                cip = proposed_cips[0]
                # Better suggestion: Review the CIP to decide next steps - combined into one action
                next_steps.append(f"Review proposed CIP {cip['id']} ({cip['title']}): Should it be accepted, or is it a requirement (WHAT vs HOW)?")
            
        # Remind about checking for requirements drift for implemented CIPs
        implemented_cips = []
        if cips_info and cips_info.get('by_status') and cips_info['by_status'].get('implemented'):
            implemented_cips = cips_info['by_status']['implemented']
            
        if implemented_cips:
            cip = implemented_cips[0]
            next_steps.append(f"Verify implementation of {cip['id']} is complete; consider closing if done")
            next_steps.append("Check for requirements drift - ensure code aligns with specified requirements")
    else:
        # If requirements framework doesn't exist, suggest setting it up
        next_steps.append("Set up requirements framework to improve requirements gathering")
    
    # Check for accepted CIPs that need implementation
    # Proper workflow: Accepted CIP → Break into backlog tasks → In Progress → Implement
    # A CIP whose work branch already shows it In Progress needs no breakdown (CIP-001C).
    if cips_info and cips_info.get('by_status') and cips_info['by_status'].get('accepted'):
        awaiting = [c for c in cips_info['by_status']['accepted']
                    if normalize_status(str(c.get('branch_status', 'accepted'))) == 'accepted']
        if awaiting:
            cip = awaiting[0]
            where = f" on its work branch {cip['branch']}" if cip.get('branch') else ""
            next_steps.append(f"Break down accepted CIP {cip['id']} ({cip['title']}) into actionable backlog tasks{where}")
    
    # Check for in-progress CIPs
    if cips_info and cips_info.get('by_status') and cips_info['by_status'].get('in_progress'):
        cip = cips_info['by_status']['in_progress'][0]
        next_steps.append(f"Continue implementing CIP {cip['id']} ({cip['title']}) backlog tasks")

    if cips_info:
        next_steps.extend(_cip_branch_steps(cips_info))
    next_steps.extend(github_steps(cips_info, backlog_info))
    
    # Check for in-progress backlog items
    if backlog_info and backlog_info.get('by_status') and backlog_info['by_status'].get('in_progress'):
        next_steps.append(f"Continue work on in-progress backlog item: {backlog_info['by_status']['in_progress'][0]['title']}")
    
    # Check for high priority backlog items
    if backlog_info and backlog_info.get('by_priority') and backlog_info['by_priority'].get('high'):
        for item in backlog_info['by_priority']['high'][:2]:  # Top 2 high priority items
            if not any(item['title'] in step for step in next_steps):  # Avoid duplicates
                next_steps.append(f"Address high priority backlog item: {item['title']}")
    
    # Check Git status for uncommitted changes
    if git_info and (git_info.get('modified_files') or git_info.get('untracked_files')):
        total_changes = len(git_info.get('modified_files', [])) + len(git_info.get('untracked_files', []))
        next_steps.append(f"Commit {total_changes} pending changes to Git repository")
    
    # If no specific tasks, suggest requirements-related activities
    if not next_steps:
        next_steps.append("Review and update project roadmap")
        next_steps.append("Consider creating new CIPs for upcoming features")
        if requirements_info.get('has_framework'):
            # Suggest general requirements activities (patterns are now optional VibeSafe guidance)
            next_steps.append("Review existing requirements - are they WHAT (outcomes) not HOW (implementation)?")

    # CIP-0017: Merge project-local next-step suggestions from .vibesafe/whats_next_local.py
    if local_mod and hasattr(local_mod, "get_local_next_steps"):
        high_local: List[str] = []
        low_local: List[str] = []
        try:
            for item in local_mod.get_local_next_steps(context or {}):
                if isinstance(item, tuple) and len(item) == 2 and item[0] == "high":
                    high_local.append(str(item[1]))
                elif isinstance(item, tuple) and len(item) == 2 and item[0] == "low":
                    low_local.append(str(item[1]))
                else:
                    low_local.append(str(item))
        except Exception as exc:
            print(f"\u26a0\ufe0f  Warning: get_local_next_steps() failed: {exc}")
        next_steps = high_local + next_steps + low_local

    return next_steps

def run_update_scripts() -> List[str]:
    """Run all update scripts to ensure registries are up to date."""
    update_scripts = [
        'backlog/update_index.py',
        'cip/update_index.py',
        'tenets/update_index.py',
        'requirements/update_index.py'
    ]
    
    results = []
    for script in update_scripts:
        if os.path.exists(script):
            try:
                output, exit_code = run_command(['python3', script])
                if exit_code == 0:
                    results.append(f"✓ Updated {script}")
                else:
                    results.append(f"✗ Failed to update {script}: {output}")
            except Exception as e:
                results.append(f"✗ Error running {script}: {str(e)}")
    
    return results

def _render_local_sections(local_mod, context: Dict[str, Any], position: str) -> None:
    """Render project-local output sections for the given position.

    Called twice from main(): once with position="before" (before all built-in
    sections) and once with position="after" (after all built-in sections).

    Args:
        local_mod: The loaded local extension module, or None.
        context: The context dict passed to the hook; a copy with 'position' set
                 is forwarded to the hook so it can filter by position.
        position: Either "before" or "after".
    """
    if not local_mod or not hasattr(local_mod, "get_local_sections"):
        return
    ctx = {**context, "position": position}
    try:
        for item in local_mod.get_local_sections(ctx):
            if len(item) == 2:
                title, lines = item
                sec_position = "after"
            elif len(item) == 3:
                title, lines, sec_position = item
            else:
                continue
            if sec_position == position:
                print_section(title)
                for line in lines:
                    print(line)
    except Exception as exc:
        print(f"\u26a0\ufe0f  Warning: get_local_sections() failed: {exc}")


def main():
    """Main entry point for the script."""
    parser = argparse.ArgumentParser(description="What's Next for VibeSafe projects")
    parser.add_argument('--no-git', action='store_true', help='Skip Git information')
    parser.add_argument('--no-color', action='store_true', help='Disable colorized output')
    parser.add_argument('--cip-only', action='store_true', help='Only show CIP information')
    parser.add_argument('--backlog-only', action='store_true', help='Only show backlog information')
    parser.add_argument('--requirements-only', action='store_true', help='Only show requirements information')
    parser.add_argument('--tenets-only', action='store_true', help='Only show tenet health')
    parser.add_argument('--quiet', action='store_true', help='Suppress all output except next steps')
    parser.add_argument('--compression-check', action='store_true', help='Show compression candidates (closed CIPs needing documentation)')
    parser.add_argument('--show-doc-spec', action='store_true', help='Display documentation specification (.vibesafe/documentation.yml)')
    parser.add_argument('--no-update', action='store_true', help='Skip running update scripts')
    parser.add_argument('--skip-validation', action='store_true', help='Skip VibeSafe structure validation')
    parser.add_argument('--no-github', action='store_true', help='Skip GitHub enrichment (no gh calls)')
    args = parser.parse_args()
    
    if args.no_color:
        Colors.disable()

    # CIP-0017: Load optional project-local extension module
    local_mod = _load_local_module()

    # Handle --compression-check flag (focused view)
    # Handle --show-doc-spec flag
    if args.show_doc_spec:
        print_section("Documentation Specification")
        
        doc_spec = load_documentation_spec()
        
        if not doc_spec:
            print(f"{Colors.YELLOW}⚠️  No documentation specification found{Colors.ENDC}")
            print(f"\nSearched locations:")
            print(f"  - .vibesafe/documentation.yml")
            print(f"  - .vibesafe/docs.yml")
            print(f"  - docs/.vibesafe.yml")
            print(f"\n{Colors.BLUE}To create a specification:{Colors.ENDC}")
            print(f"  1. Create .vibesafe/documentation.yml")
            print(f"  2. Define documentation system and compression targets")
            
            # Check for compression guide (project-agnostic)
            possible_guides = [
                'docs/source/compression-guide.md',
                'docs/compression-guide.md',
                'docs/compression.md',
            ]
            guide_found = None
            for guide in possible_guides:
                if os.path.exists(guide):
                    guide_found = guide
                    break
            
            if guide_found:
                print(f"  3. See: {Colors.BLUE}{guide_found}{Colors.ENDC} for examples\n")
            else:
                print(f"  3. Example: system: sphinx-myst (Markdown with Sphinx), targets: {{infrastructure: docs/source/architecture.md}}\n")
            
            return
        
        # Display the specification
        print(f"{Colors.GREEN}✓ Documentation specification found{Colors.ENDC}\n")
        
        doc_config = doc_spec.get('documentation', {})
        print(f"{Colors.BOLD}System:{Colors.ENDC} {doc_config.get('system', 'unknown')}")
        print(f"{Colors.BOLD}Source Directory:{Colors.ENDC} {doc_config.get('source_dir', 'N/A')}")
        print(f"{Colors.BOLD}Build Directory:{Colors.ENDC} {doc_config.get('build_dir', 'N/A')}")
        print(f"{Colors.BOLD}Format:{Colors.ENDC} {doc_config.get('format', 'N/A')}")
        
        print(f"\n{Colors.BOLD}Compression Targets:{Colors.ENDC}")
        targets = doc_config.get('targets', {})
        if targets:
            for cip_type, target in targets.items():
                print(f"  {cip_type.capitalize():15} → {target}")
        else:
            print(f"  {Colors.YELLOW}No targets defined{Colors.ENDC}")
        
        # Show key documentation files
        key_files = {
            'compression_guide': 'Compression Guide',
            'whats_next_guide': 'What\'s Next Guide',
            'getting_started': 'Getting Started'
        }
        
        has_files = False
        for key, label in key_files.items():
            file_path = doc_config.get(key)
            if file_path:
                if not has_files:
                    print(f"\n{Colors.BOLD}Key Documentation Files:{Colors.ENDC}")
                    has_files = True
                exists = "✓" if os.path.exists(file_path) else "✗"
                color = Colors.GREEN if exists == "✓" else Colors.RED
                print(f"  {color}{exists}{Colors.ENDC} {label:20} → {file_path}")
        
        print()
        return
    
    if args.compression_check:
        cips_info = scan_cips()
        candidates = get_closed_cips_needing_compression(cips_info)
        
        print_section("Compression Candidates")
        
        if not candidates:
            print(f"{Colors.GREEN}No closed CIPs need compression. All up to date!{Colors.ENDC}\n")
            return
        
        print(f"{Colors.BOLD}Found {len(candidates)} closed CIP(s) needing compression:{Colors.ENDC}\n")
        
        for i, cip in enumerate(candidates, 1):
            days_str = f"{cip['days_since_closure']} days ago" if cip['days_since_closure'] is not None else "recently"
            priority_color = Colors.RED if cip['priority'] == 'high' else Colors.YELLOW if cip['priority'] == 'medium' else Colors.ENDC
            
            print(f"{i}. CIP-{cip['id']}: {cip['title']}")
            print(f"   Closed: {days_str}")
            print(f"   Priority: {priority_color}{cip['priority'].capitalize()}{Colors.ENDC}")
            
            if cip.get('no_frontmatter'):
                print(f"   {Colors.YELLOW}⚠ Missing frontmatter{Colors.ENDC}")
            
            print()
        
        # Detect batch compression opportunity
        is_batch = detect_batch_compression_opportunity(cips_info)
        if is_batch:
            print(f"{Colors.YELLOW}💡 Batch compression opportunity: 3+ CIPs closed within 7 days{Colors.ENDC}\n")
        
        print(f"{Colors.BLUE}Next steps:{Colors.ENDC}")
        print(f"  1. Copy template: cp templates/compression_checklist.md cip/cip0012-compression.md")
        print(f"  2. Fill out checklist for each CIP")
        print(f"  3. Compress into formal documentation")
        print(f"  4. Set compressed: true in CIP frontmatter\n")
        
        return

    # CIP-0017: Render any "before" local sections (project-specific alerts/blockers)
    # Context is not yet fully assembled here, so we pass an args-only context for
    # the "before" pass. Full context is built after scans for the "after" pass.
    _render_local_sections(local_mod, {"args": args}, "before")

    # Run update scripts first if not disabled
    if not args.no_update and not args.quiet:
        print_section("Updating Registries")
        update_results = run_update_scripts()
        for result in update_results:
            print(result)
        print()  # Add a blank line for spacing
    
    # Get Git info if requested
    git_info = {}
    if not args.no_git and not args.quiet:
        git_info = get_git_status()
        
        if git_info.get('current_branch'):
            print(f"{Colors.BOLD}Current Branch:{Colors.ENDC} {git_info['current_branch']}")
            print("")
        
        if git_info.get('recent_commits'):
            print(f"{Colors.BOLD}Recent Commits:{Colors.ENDC}")
            for commit in git_info['recent_commits']:
                print(f"  {Colors.YELLOW}{commit['hash']}{Colors.ENDC} {commit['message']}")
            print("")
    
    # CIP-001A: GitHub enrichment is on only when gh, a GitHub origin and gh auth all work
    github_repo = None if args.no_github else github_eligible()
    github = GitHubResolver(github_repo) if github_repo else None

    # Get CIP info if not backlog-only
    cips_info = {}
    if not (args.backlog_only or args.requirements_only or args.tenets_only):
        cips_info = scan_cips()
        if not args.no_git:
            annotate_cip_branches(cips_info)
        if github:
            annotate_github(github, cips_info)
        
        if not args.quiet:
            print(f"{Colors.BOLD}CIPs:{Colors.ENDC}")
            print(f"  Total: {cips_info['total']}")
            
            if cips_info['by_status']['proposed']:
                print(f"  {Colors.YELLOW}Proposed:{Colors.ENDC} {len(cips_info['by_status']['proposed'])}")
                for cip in cips_info['by_status']['proposed']:
                    title = cip.get('title', 'Untitled')
                    if cip.get('no_frontmatter'):
                        title += f" {Colors.RED}(No frontmatter){Colors.ENDC}"
                    print(f"    - {cip['id']}: {title}{_github_suffix(cip)}")
            
            if cips_info['by_status']['accepted']:
                print(f"  {Colors.BLUE}Accepted:{Colors.ENDC} {len(cips_info['by_status']['accepted'])}")
                for cip in cips_info['by_status']['accepted']:
                    print(f"    - {cip['id']}: {cip.get('title', 'Untitled')}{_cip_branch_suffix(cip)}{_github_suffix(cip)}")
            
            in_progress_cips = cips_info['by_status'].get('in_progress', [])
            if in_progress_cips:
                print(f"  {Colors.BLUE}In Progress:{Colors.ENDC} {len(in_progress_cips)}")
                for cip in in_progress_cips:
                    print(f"    - {cip['id']}: {cip.get('title', 'Untitled')}{_cip_branch_suffix(cip)}{_github_suffix(cip)}")
            
            if cips_info['by_status']['implemented']:
                print(f"  {Colors.GREEN}Implemented:{Colors.ENDC} {len(cips_info['by_status']['implemented'])}")
            
            if cips_info['by_status']['closed']:
                print(f"  Closed: {len(cips_info['by_status']['closed'])}")
            
            for label, key in (("Deferred", 'deferred'), ("Rejected", 'rejected')):
                if cips_info['by_status'].get(key):
                    print(f"  {label}: {len(cips_info['by_status'][key])}")
            
            if cips_info['without_frontmatter']:
                print(f"  {Colors.RED}Missing Frontmatter:{Colors.ENDC} {len(cips_info['without_frontmatter'])}")
                for cip in cips_info['without_frontmatter']:
                    print(f"    - {cip['id']}: {cip.get('title', 'Untitled')}")
            
            print("")

        # CoE section (CIP-0016): shown alongside CIPs when coe/ directory exists
        coes_info = scan_coes()
        if coes_info and github:
            annotate_github(github, coes_info)
        if coes_info and not args.quiet:
            open_coes = coes_info['by_status']['open']
            analysed_coes = coes_info['by_status']['analysed']
            closed_coes = coes_info['by_status']['closed']
            print(f"{Colors.BOLD}CoEs (Correction of Error):{Colors.ENDC}")
            print(f"  Total: {coes_info['total']}")
            if open_coes:
                print(f"  {Colors.RED}Open:{Colors.ENDC} {len(open_coes)}")
                for coe in open_coes:
                    print(f"    - [Class {coe['class']}] {coe['title']} ({coe['id']}){_github_suffix(coe)}")
            if analysed_coes:
                print(f"  {Colors.YELLOW}Analysed:{Colors.ENDC} {len(analysed_coes)}")
                for coe in analysed_coes:
                    print(f"    - [Class {coe['class']}] {coe['title']} ({coe['id']}){_github_suffix(coe)}")
            if closed_coes:
                print(f"  Closed: {len(closed_coes)}")
            print("")
    
    # Get backlog info if not cip-only
    backlog_info = {}
    if not (args.cip_only or args.requirements_only or args.tenets_only):
        backlog_info = scan_backlog()
        if github:
            annotate_github(github, backlog_info)
        
        if not args.quiet:
            print(f"{Colors.BOLD}Backlog:{Colors.ENDC}")
            print(f"  Total: {backlog_info['total']}")
            
            if backlog_info['by_status']['in_progress']:
                print(f"  {Colors.BLUE}In Progress:{Colors.ENDC} {len(backlog_info['by_status']['in_progress'])}")
                for task in backlog_info['by_status']['in_progress']:
                    print(f"    - {task['title']} ({task['id']}){_github_suffix(task)}")
            
            if backlog_info['by_status']['ready']:
                print(f"  {Colors.GREEN}Ready:{Colors.ENDC} {len(backlog_info['by_status']['ready'])}")
                for task in backlog_info['by_status']['ready']:
                    print(f"    - {task['title']} ({task['id']}){_github_suffix(task)}")
            
            if backlog_info['by_status']['proposed']:
                print(f"  {Colors.YELLOW}Proposed:{Colors.ENDC} {len(backlog_info['by_status']['proposed'])}")
                for task in backlog_info['by_status']['proposed']:
                    print(f"    - {task['title']} ({task['id']}){_github_suffix(task)}")
            
            if backlog_info['by_priority']['high']:
                print(f"  {Colors.RED}High Priority:{Colors.ENDC} {len(backlog_info['by_priority']['high'])}")
                for task in backlog_info['by_priority']['high']:
                    print(f"    - {task['title']} ({task['id']}){_github_suffix(task)}")
            
            print("")

    full_view = not (args.cip_only or args.backlog_only or args.requirements_only or args.tenets_only)
    if github and full_view and not args.quiet:
        print_github_glance(github_glance(github), github.slug, cips_info)
    
    # CIP-0011: tenet health and requirement coverage, read from frontmatter
    health = None
    if full_view or args.tenets_only:
        health = tenet_health()
        if not args.quiet:
            print_tenet_health(health)

    requirements_info = {}
    coverage = None
    if full_view or args.requirements_only:
        requirements_info = scan_requirements()
        if requirements_info['has_framework']:
            coverage = requirement_coverage()
        if not args.quiet:
            print_requirement_coverage(coverage)

    # Check tenet status
    tenet_info = check_tenet_status()
    
    # Run validation if not skipped
    validation_info = {}
    if not args.skip_validation:
        validation_info = run_validation()
    
    # Detect gaps and generate AI prompts
    gaps = detect_gaps()
    ai_prompts = generate_ai_prompts(gaps)
    gaps_info = {
        'gaps': gaps,
        'prompts': ai_prompts
    }

    # CIP-0017: Build context dict for local hooks (Task 2)
    context = {
        "git_info": git_info,
        "cips_info": cips_info,
        "backlog_info": backlog_info,
        "requirements_info": requirements_info,
        "tenet_health": health,
        "requirement_coverage": coverage,
        "github_repo": github_repo,
        "args": args,
    }

    # Generate next steps
    if args.tenets_only:
        next_steps = tenet_health_steps(health)
    elif args.cip_only:
        next_steps = generate_next_steps(git_info, cips_info, {}, {}, tenet_info, validation_info, gaps_info, local_mod, context)
    elif args.backlog_only:
        next_steps = generate_next_steps(git_info, {}, backlog_info, {}, tenet_info, validation_info, gaps_info, local_mod, context)
    elif args.requirements_only:
        next_steps = generate_next_steps(git_info, {'by_status': {'proposed': []}}, {'by_status': {'proposed': []}, 'by_priority': {'high': []}}, requirements_info, tenet_info, validation_info, gaps_info, local_mod, context,
                                         requirement_coverage=coverage)
    else:
        next_steps = generate_next_steps(git_info, cips_info, backlog_info, requirements_info, tenet_info, validation_info, gaps_info, local_mod, context,
                                         tenet_health=health, requirement_coverage=coverage)

    if next_steps:
        print_section("Suggested Next Steps")
        for i, step in enumerate(next_steps, 1):
            print(f"{i}. {step}")
    
    # Output files needing frontmatter
    if not args.quiet and not args.requirements_only and (cips_info.get('without_frontmatter') or backlog_info.get('without_frontmatter')):
        print_section("Files Needing YAML Frontmatter")
        
        if cips_info.get('without_frontmatter'):
            print(f"{Colors.BOLD}CIPs Needing Frontmatter:{Colors.ENDC}")
            for cip in cips_info['without_frontmatter']:
                print(f"  {Colors.YELLOW}{cip['path']}{Colors.ENDC}")
        
        if backlog_info.get('without_frontmatter'):
            print(f"{Colors.BOLD}Backlog Items Needing Frontmatter:{Colors.ENDC}")
            for item in backlog_info['without_frontmatter']:
                print(f"  {Colors.YELLOW}{item['path']}{Colors.ENDC}")
    
    # CIP-0017: Render any "after" local sections (supplementary project-specific info)
    _render_local_sections(local_mod, context, "after")

    if not args.requirements_only and not args.quiet:
        print("\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nOperation canceled by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n{Colors.RED}Error:{Colors.ENDC} {str(e)}")
        sys.exit(1) 