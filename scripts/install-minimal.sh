#!/bin/bash
# VibeSafe Clean Installation Script
# Implements the Clean Installation Philosophy from CIP-000E
# 
# PHILOSOPHY: Install = Reinstall
# - Always overwrite VibeSafe system files (templates, system READMEs, cursor rules, scripts)
# - Always preserve user content (project README, user tasks/CIPs/tenets, .venv)
# - Shared context files (CLAUDE.md, AGENTS.md, Copilot instructions): update only the
#   marked VibeSafe section and preserve everything outside it

# ANSI color codes for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Default configuration (can be overridden via environment variables)
: "${VIBESAFE_REPO_URL:=https://github.com/lawrennd/vibesafe.git}"
: "${VIBESAFE_SKIP_CLONE:=false}"
: "${VIBESAFE_TEMPLATES_DIR:=}"
: "${VIBESAFE_DEBUG:=false}"
: "${VIBESAFE_INSTALL_WHATS_NEXT:=true}"

# Function to check if a command exists
command_exists() {
  command -v "$1" >/dev/null 2>&1
}

# Function for debug output
debug() {
  if [ "$VIBESAFE_DEBUG" = "true" ]; then
    echo "[DEBUG] $1"
  fi
}

# Function to print banner
print_banner() {
  echo -e "${GREEN}"
  echo "██╗   ██╗██╗██████╗ ███████╗███████╗ █████╗ ███████╗███████╗"
  echo "██║   ██║██║██╔══██╗██╔════╝██╔════╝██╔══██╗██╔════╝██╔════╝"
  echo "██║   ██║██║██████╔╝█████╗  ███████╗███████║█████╗  █████╗  "
  echo "╚██╗ ██╔╝██║██╔══██╗██╔══╝  ╚════██║██╔══██║██╔══╝  ██╔══╝  "
  echo " ╚████╔╝ ██║██████╔╝███████╗███████║██║  ██║██║     ███████╗"
  echo "  ╚═══╝  ╚═╝╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝╚═╝     ╚══════╝"
  echo -e "${NC}"
  echo "Clean Installation Script"
  echo "-------------------------"
  echo "System files will be updated, user content will be preserved"
  echo ""
}

# Function to create system template files (always overwrite)
create_system_template() {
  local dir="$1"
  local file="$2"
  local content="$3"
  
  # Make sure the directory exists
  mkdir -p "$dir"
  
  echo "$content" > "$dir/$file"
  debug "Created/updated system template: $dir/$file"
}

# Function to check for and offer ai-requirements migration
check_ai_requirements_migration() {
  # Check if ai-requirements exists and contains user files
  if [ -d "ai-requirements" ] && [ ! -f "ai-requirements/DEPRECATED.md" ]; then
    echo -e "${YELLOW}"
    echo "⚠️  AI-Requirements Framework Detected"
    echo "========================================${NC}"
    echo ""
    echo "VibeSafe has simplified its requirements approach (CIP-0011 Phase 1)."
    echo "The ai-requirements/ framework has been replaced by a simpler requirements/ structure."
    echo ""
    echo "What changed:"
    echo "  - ✅ Simple YAML frontmatter (no complex prompts/patterns required)"
    echo "  - ✅ Clear WHAT vs HOW distinction"
    echo "  - ✅ Bottom-up linking (requirements link to tenets)"
    echo "  - ✅ Patterns moved to VibeSafe's docs as optional guidance"
    echo ""
    echo "Action needed:"
    echo "  1. Your ai-requirements/ directory will remain unchanged"
    echo "  2. New requirements/ structure will be created"
    echo "  3. Migration guide: https://github.com/lawrennd/vibesafe/blob/main/docs/source/workflow.md#migrating-from-ai-requirements"
    echo "  4. Migrate your actual requirements manually when ready"
    echo ""
    echo -e "${GREEN}Continuing installation...${NC}"
    echo ""
  fi
}

# Function to preserve user content while updating system files
install_system_files() {
  local templates_dir="$1"
  
  echo "Installing VibeSafe system files..."
  
  # ALWAYS OVERWRITE: VibeSafe system files
  if [ -d "$templates_dir/templates" ]; then
    debug "Installing from repository templates"
    
    # Install system template files (always overwrite)
    system_templates=(
      "backlog/README.md"
      "backlog/task_template.md"
      "backlog/update_index.py"
      "cip/README.md"
      "cip/cip_template.md"
      "coe/README.md"
      "coe/coe_template.md"
      "tenets/README.md"
      "tenets/tenet_template.md"
      "tenets/combine_tenets.py"
      "requirements/README.md"
    )
    
    for template in "${system_templates[@]}"; do
      if [ -f "$templates_dir/templates/$template" ]; then
        target_dir=$(dirname "$template")
        mkdir -p "$target_dir"
        cp -f "$templates_dir/templates/$template" "$template"
        debug "Installed system file: $template"
      fi
    done
    
    # Install Requirements framework (replaces AI-Requirements)
    if [ -d "$templates_dir/templates/requirements" ]; then
      debug "Installing Requirements framework"
      mkdir -p requirements
      cp -f "$templates_dir/templates/requirements/"* requirements/ 2>/dev/null || true
      echo "  ✅ Requirements framework installed (ai-requirements is deprecated)"
    fi
    
    # Generate AI assistant context files from base prompts (CIP-0012 Phase 2)
    # Default: generate for all platforms (respects user autonomy)
    local target_platform="${VIBESAFE_PLATFORM:-all}"
    if [ -d "$templates_dir/templates/prompts" ]; then
      debug "Generating AI context for platform: $target_platform"
      generate_prompts_for_platform "$target_platform" "$templates_dir"
    elif [ -d "$templates_dir/templates/.cursor" ]; then
      # Fallback: Legacy cursor rules installation (backward compatibility)
      debug "Using legacy cursor rules installation (templates/prompts not found)"
      mkdir -p .cursor/rules
      cp -f "$templates_dir/templates/.cursor/rules/"* .cursor/rules/ 2>/dev/null || true
    fi
    
  else
    debug "No templates directory found, creating minimal system files"
    install_minimal_system_files
  fi
  
  echo "✅ VibeSafe system files installed"
}

# Function to install minimal system files when no repo is available
install_minimal_system_files() {
  debug "Installing minimal system files"
  
  # Create directory structure
  mkdir -p backlog/{documentation,features,infrastructure,bugs}
  mkdir -p cip
  mkdir -p coe
  mkdir -p tenets
  mkdir -p requirements
  
  # Backlog system files
  create_system_template "backlog" "README.md" "# Backlog System
This directory contains tasks for the project.

## Structure
- features/: New feature tasks
- bugs/: Bug fix tasks  
- documentation/: Documentation tasks
- infrastructure/: Infrastructure tasks

Use task_template.md to create new tasks."

  create_system_template "backlog" "task_template.md" "---
id: \"YYYY-MM-DD_short-name\"
title: \"Task Title\"
status: \"Proposed\"
priority: \"Medium\"
created: \"YYYY-MM-DD\"
last_updated: \"YYYY-MM-DD\"
category: \"features\"
---

# Task: Task Title

## Description

Brief description of what needs to be done.

## Acceptance Criteria

- [ ] Criterion 1
- [ ] Criterion 2
- [ ] Criterion 3

## Implementation Notes

Any technical notes or considerations.

## Progress Updates

### YYYY-MM-DD
Task created."
  
  # CIP system files
  create_system_template "cip" "README.md" "# Code Improvement Proposals (CIPs)
This directory contains Code Improvement Proposals for the project.

## Overview
CIPs document planned improvements to the codebase.

Use cip_template.md to create new CIPs."

  create_system_template "cip" "cip_template.md" "---
id: \"XXXX\"
title: \"CIP Title\"
status: \"Proposed\"
created: \"YYYY-MM-DD\"
last_updated: \"YYYY-MM-DD\"
author: \"Author Name\"
---

# CIP-XXXX: CIP Title

## Status
- [ ] Proposed
- [ ] Accepted
- [ ] Implemented
- [ ] Closed

## Description
Brief overview of the proposed improvement.

## Motivation
Why this change is needed.

## Implementation
How the change will be implemented."

  # Tenets system files
  create_system_template "tenets" "README.md" "# Tenets
This directory contains the guiding principles for the project.

Use tenet_template.md to create new tenets."

  create_system_template "tenets" "tenet_template.md" "## Tenet: [id]

**Title**: [Concise Title]

**Description**: [Description of the tenet]

**Rationale**: [Why this tenet is important]

**Examples**: [Examples of how this tenet applies]"

  # Basic AI-Requirements files
  create_system_template "ai-requirements" "README.md" "# AI-Assisted Requirements Framework

This directory contains the framework for AI-assisted requirements gathering and management."
}

# Function to preserve project README if it exists, create if missing
preserve_project_readme() {
  echo "Checking project README.md..."
  
  if [ ! -f "README.md" ]; then
    echo "Creating project README.md..."
    cat > README.md << 'EOL'
# Project Name

This project uses [VibeSafe](https://github.com/lawrennd/vibesafe) for project management.

## Project Structure

- **tenets/**: Project tenets and guiding principles
- **backlog/**: Task tracking system
- **cip/**: Code Improvement Plans
- **ai-requirements/**: AI-Assisted Requirements Framework

## Getting Started

1. Define your project tenets in the `tenets/` directory
2. Use the `backlog/` to track tasks and issues
3. Document code improvements using CIPs in the `cip/` directory
4. Use the AI-Requirements framework for structured requirements gathering

For more information, visit: https://github.com/lawrennd/vibesafe
EOL
    debug "Created project README.md"
    echo "✅ Created project README.md"
  else
    echo "✅ Existing README.md preserved"
    debug "Preserved existing project README.md"
  fi
}

# Function to setup the "What's Next" script
# A legacy VibeSafe .venv holds PyYAML and, at most, python-frontmatter and the
# packaging tools. Anything else means the venv belongs to the project, however
# small it is, and must not be deleted.
is_legacy_vibesafe_venv() {
  local venv="$1"
  local names
  names=$("$venv/bin/python" -m pip list --format=freeze 2>/dev/null | cut -d= -f1 | tr 'A-Z_' 'a-z-') || return 1
  echo "$names" | grep -qx "pyyaml" || return 1
  local name
  for name in $names; do
    case "$name" in
      pyyaml|python-frontmatter|pip|setuptools|wheel) ;;
      *) return 1 ;;
    esac
  done
  return 0
}

setup_whats_next() {
  echo "Setting up 'What's Next' script..."
  
  # Check if Python 3 is available
  if ! command_exists python3; then
    echo -e "${YELLOW}Warning: Python 3 is required for the 'What's Next' script but not found.${NC}"
    echo "The script will not be installed. You can install it later with ./install-whats-next.sh"
    return 1
  fi
  
  # Try to find and install the What's Next script
  local whats_next_source=""
  
  if [ -n "$VIBESAFE_TEMPLATES_DIR" ] && [ -f "$VIBESAFE_TEMPLATES_DIR/scripts/whats_next.py" ]; then
    whats_next_source="$VIBESAFE_TEMPLATES_DIR/scripts/whats_next.py"
  elif [ -f "scripts/whats_next.py" ]; then
    whats_next_source="scripts/whats_next.py"
  fi
  
  if [ -n "$whats_next_source" ]; then
    WHATS_NEXT_INSTALLED="true"
    # Copy the script if it's not already in place
    if [ "$whats_next_source" != "scripts/whats_next.py" ]; then
      mkdir -p scripts
      cp "$whats_next_source" "scripts/whats_next.py"
    fi
    
    # Clean up old .venv if it's an orphaned VibeSafe venv
    if [ -d ".venv" ]; then
      if [ -f ".venv/bin/python" ]; then
        if is_legacy_vibesafe_venv ".venv"; then
          if [ -d ".venv-vibesafe" ]; then
            # Orphaned .venv detected (likely from testing) - just warn
            echo -e "${YELLOW}⚠️  Note: Found orphaned .venv (old VibeSafe venv)${NC}"
            echo -e "${YELLOW}   .venv-vibesafe already exists and is active${NC}"
            echo -e "${YELLOW}   You can safely remove .venv manually: rm -rf .venv${NC}"
          else
            # Normal migration case - remove and recreate
            echo -e "${YELLOW}Migrating old VibeSafe virtual environment...${NC}"
            echo -e "${YELLOW}Removing old .venv (will be recreated as .venv-vibesafe)...${NC}"
            rm -rf .venv
            echo -e "${GREEN}✓ Removed old .venv (VibeSafe will create .venv-vibesafe)${NC}"
          fi
        else
          if [ ! -d ".venv-vibesafe" ]; then
            echo -e "${YELLOW}Note: Found existing .venv (appears to be project venv)${NC}"
            echo -e "${YELLOW}      Creating .venv-vibesafe for VibeSafe scripts${NC}"
          fi
        fi
      fi
    fi
    
    # Run the installation script for What's Next
    if [ -f "./install-whats-next.sh" ]; then
      debug "Running existing install-whats-next.sh"
      ./install-whats-next.sh
    else
      echo "Creating basic What's Next setup..."
      
      # Create virtual environment if it doesn't exist (preserve if exists)
      if [ ! -d ".venv-vibesafe" ]; then
        python3 -m venv .venv-vibesafe
        debug "Created virtual environment"
      else
        debug "Preserved existing virtual environment"
      fi

      # Install dependencies
      .venv-vibesafe/bin/pip install -q PyYAML 'python-frontmatter>=1.0.0,<1.2'
      
      # Create wrapper script (always overwrite - it's a system file)
cat > whats-next << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
.venv-vibesafe/bin/python scripts/whats_next.py "$@"
EOF
chmod +x whats-next
      debug "Created whats-next wrapper script"
    fi
    
    echo "✅ What's Next script installed"
    return 0
  else
    echo -e "${RED}❌ Error: Could not find whats_next.py script${NC}"
    echo -e "${YELLOW}   whats-next script will not be available${NC}"
    echo -e "${YELLOW}   This is expected with VIBESAFE_SKIP_CLONE=true${NC}"
    return 1
  fi
}

# Function to detect if this is a dogfood install (VibeSafe installing into itself)
is_dogfood_install() {
  # Check if we have templates/ with VibeSafe system files
  if [ -d "templates/.cursor/rules" ] && [ -f "templates/scripts/whats_next.py" ]; then
    return 0  # True - this is dogfood
  fi
  return 1  # False - regular install
}

# Function to get VibeSafe gitignore entries
get_vibesafe_gitignore_entries() {
  # Detect dogfood install
  local is_dogfood=false
  if is_dogfood_install; then
    is_dogfood=true
  fi
  
  cat << EOF

# VibeSafe System Files (Auto-added during installation)
# These are VibeSafe infrastructure - not your project content

# VibeSafe virtual environment (no trailing slash so worktree symlinks are ignored too)
.venv-vibesafe

# Backlog system files
backlog/README.md
backlog/task_template.md
backlog/update_index.py
backlog/index.md

# CIP system files  
cip/README.md
cip/cip_template.md

# CoE system files
coe/README.md
coe/coe_template.md

# AI assistant context files (VibeSafe-managed, CIP-0012)
.cursor/rules/
.cursor/rules/project_tenet_*.mdc
.github/copilot-instructions.md
CLAUDE.md
AGENTS.md

# VibeSafe scripts and tools
scripts/whats_next.py
scripts/validate_vibesafe_structure.py
install-whats-next.sh
whats-next
EOF

  # Only add templates/ to gitignore for non-dogfood installs
  if [ "$is_dogfood" = "false" ]; then
    cat << 'EOF'

# VibeSafe templates directory (source files for VibeSafe development)
templates/
EOF
  fi

  cat << 'EOF'

# Requirements system files
requirements/README.md
requirements/requirement_template.md

# AI-Requirements framework (VibeSafe-managed)
ai-requirements/README.md
ai-requirements/requirement_template.md
ai-requirements/prompts/
ai-requirements/patterns/
ai-requirements/integrations/
ai-requirements/examples/
ai-requirements/guidance/

# Tenets system files
tenets/README.md
tenets/tenet_template.md
tenets/combine_tenets.py

# VibeSafe documentation (system files)
docs/whats_next_script.md
docs/yaml_frontmatter_examples.md
EOF
}

# Function to check if a pattern is already covered in .gitignore
check_gitignore_coverage() {
  local pattern="$1"
  local gitignore_file="${2:-.gitignore}"
  
  # Return 1 (not covered) if .gitignore doesn't exist
  if [ ! -f "$gitignore_file" ]; then
    return 1
  fi
  
  # Check if the exact pattern exists (accounting for comments and whitespace)
  if grep -Fxq "$pattern" "$gitignore_file" 2>/dev/null; then
    return 0  # Pattern is covered
  fi
  
  # For directory patterns, also check if parent directories are ignored
  if [[ "$pattern" == *"/" ]]; then
    local parent_dir=$(dirname "$pattern")
    if [ "$parent_dir" != "." ] && [ "$parent_dir" != "/" ]; then
      if grep -Fxq "$parent_dir" "$gitignore_file" 2>/dev/null || \
         grep -Fxq "${parent_dir}/" "$gitignore_file" 2>/dev/null; then
        return 0  # Pattern is covered by parent directory
      fi
    fi
  fi
  
  return 1  # Pattern is not covered
}

# Function to clean up spurious cursor rules from previous buggy installations
cleanup_spurious_cursor_rules() {
  local rules_dir=".cursor/rules"
  
  # Only cleanup if directory exists
  if [ ! -d "$rules_dir" ]; then
    return 0
  fi
  
  debug "Checking for spurious cursor rule files from previous installations..."
  
  # Count spurious files before cleanup
  local spurious_count=0
  
  # Known spurious patterns from the tenet generation bug
  # These are definitely spurious based on the bug that processed entire project
  local patterns=(
    "project_tenet_2024-*.mdc"  # Backlog tasks with dates
    "project_tenet_2025-*.mdc"
    "project_tenet_cip*.mdc"     # CIP files
    "project_tenet_about.mdc"    # Random project files
    "project_tenet_philosophy.mdc"
    "project_tenet_LICENSE.mdc"
    "project_tenet_AUTHORS.mdc"
    "project_tenet_README.mdc"
    "project_tenet_tenet_template.mdc"  # Generated from the tenet template
    "project_tenet_vibesafe-tenets.mdc" # Combined VibeSafe tenets, not a tenet
    "project_tenet_index.mdc"
    "project_tenet_*-prompt.mdc"  # AI-requirements prompts
    "project_tenet_*-example.mdc" # AI-requirements examples
    "project_tenet_*-integration.mdc" # AI-requirements integration files
    "project_tenet_getting_started.mdc"
    "project_tenet_dev-intro.mdc"
    "project_tenet_future.mdc"
    "project_tenet_cpython-timings.mdc"
    "project_tenet_task_template.mdc"  # Template files (not actual tenets)
    "project_tenet_requirement_template.mdc"
  )
  
  # Find and remove spurious files
  for pattern in "${patterns[@]}"; do
    local files=$(find "$rules_dir" -name "$pattern" 2>/dev/null)
    if [ -n "$files" ]; then
      while IFS= read -r file; do
        if [ -f "$file" ]; then
          debug "Removing spurious file: $(basename "$file")"
          rm -f "$file"
          ((spurious_count++))
        fi
      done <<< "$files"
    fi
  done
  
  # Report cleanup results
  if [ $spurious_count -gt 0 ]; then
    echo "✅ Cleaned up $spurious_count spurious cursor rule file(s) from previous installation"
  else
    debug "No spurious cursor rule files found"
  fi
}

# Global variables to track validation status
VALIDATION_RAN=false
VALIDATION_SKIP_REASON=""

# Function to run VibeSafe structure validation
run_vibesafe_validation() {
  # Skip validation if requested (useful for CI/CD)
  if [ -n "$VIBESAFE_SKIP_VALIDATION" ]; then
    VALIDATION_SKIP_REASON="skipped via VIBESAFE_SKIP_VALIDATION"
    debug "Skipping validation (VIBESAFE_SKIP_VALIDATION set)"
    return 0
  fi
  
  # Skip if validation script doesn't exist yet
  if [ ! -f "scripts/validate_vibesafe_structure.py" ]; then
    VALIDATION_SKIP_REASON="validator script not installed"
    debug "Validation script not found, skipping validation"
    return 0
  fi
  
  # Skip if .venv-vibesafe doesn't exist
  if [ ! -d ".venv-vibesafe" ]; then
    VALIDATION_SKIP_REASON="VibeSafe virtual environment not found (.venv-vibesafe missing)"
    echo -e "${RED}⚠️  Cannot run validation: .venv-vibesafe not found${NC}"
    echo -e "${YELLOW}   Run './install-whats-next.sh' to set up the environment${NC}"
    return 1
  fi
  
  echo -e "${YELLOW}Validating VibeSafe structure...${NC}"
  
  # Run validator in dry-run mode to see what would be fixed
  dry_run_output=$(.venv-vibesafe/bin/python scripts/validate_vibesafe_structure.py --dry-run --fix --fix-links 2>&1)
  validation_exit=$?
  
  # If validation passed (exit code 0), we're done
  if [ $validation_exit -eq 0 ]; then
    echo -e "${GREEN}✓ VibeSafe structure validated successfully${NC}"
    VALIDATION_RAN=true
    return 0
  fi
  
  # Validation found issues - show the dry-run output
  echo "$dry_run_output"
  echo ""
  
  # Count how many fixes would be applied
  fix_count=$(echo "$dry_run_output" | grep -oE 'WOULD FIX \([0-9]+\)' | grep -oE '[0-9]+' | head -1)
  
  if [ -z "$fix_count" ] || [ "$fix_count" -eq 0 ]; then
    # No auto-fixable issues, just errors/warnings
    echo -e "${YELLOW}⚠  Validation found issues that require manual fixes${NC}"
    echo -e "${YELLOW}   Run './scripts/validate_vibesafe_structure.py' for details${NC}"
    return 0
  fi
  
  # Prompt user to apply fixes
  echo -e "${YELLOW}Found ${fix_count} issue(s) that can be auto-fixed.${NC}"
  echo ""
  
  # In non-interactive mode (CI/CD), skip the prompt
  if [ ! -t 0 ]; then
    echo -e "${YELLOW}⚠  Non-interactive mode detected. Skipping automatic fixes.${NC}"
    echo -e "${YELLOW}   Run './scripts/validate_vibesafe_structure.py --fix --fix-links' manually${NC}"
    return 0
  fi
  
  read -p "Apply automatic fixes? [y/N] " -n 1 -r
  echo ""
  
  if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Applying automatic fixes...${NC}"
    .venv-vibesafe/bin/python scripts/validate_vibesafe_structure.py --fix --fix-links
    fix_exit=$?
    
    if [ $fix_exit -eq 0 ]; then
      echo -e "${GREEN}✓ Applied ${fix_count} automatic fix(es)${NC}"
      VALIDATION_RAN=true
    else
      echo -e "${YELLOW}⚠  Some fixes applied, but validation still reports issues${NC}"
      echo -e "${YELLOW}   Run './scripts/validate_vibesafe_structure.py' for details${NC}"
    fi
  else
    echo -e "${YELLOW}⚠  Skipped automatic fixes${NC}"
    echo -e "${YELLOW}   Run './scripts/validate_vibesafe_structure.py --fix --fix-links' to apply later${NC}"
  fi
  
  return 0
}

# ==============================================================================
# Platform Adapter Functions (CIP-0012 Phase 1)
# ==============================================================================
# These functions generate platform-specific AI context files from base prompts
# in templates/prompts/. Implemented as stubs in Phase 1, full implementation
# in Phase 2.

# Main dispatcher function for platform-specific prompt generation
generate_prompts_for_platform() {
  local platform="$1"
  local base_dir="${2:-.}"
  
  debug "Generating prompts for platform: $platform"
  
  case "$platform" in
    cursor)
      generate_cursor_rules "$base_dir"
      ;;
    copilot)
      generate_copilot_prompts "$base_dir"
      ;;
    claude)
      generate_claude_context "$base_dir"
      ;;
    codex)
      generate_codex_context "$base_dir"
      ;;
    all)
      generate_cursor_rules "$base_dir"
      generate_copilot_prompts "$base_dir"
      generate_claude_context "$base_dir"
      generate_codex_context "$base_dir"
      ;;
    *)
      echo -e "${YELLOW}Warning: Unknown platform '$platform', using generic context${NC}"
      generate_generic_context "$base_dir"
      ;;
  esac
}

# Generate Cursor-specific .mdc files with YAML frontmatter
generate_cursor_rules() {
  local base_dir="${1:-.}"
  local prompts_dir="$base_dir/templates/prompts"
  local output_dir=".cursor/rules"
  
  debug "Generating Cursor rules from base prompts"
  
  # Check if prompts directory exists
  if [ ! -d "$prompts_dir" ]; then
    debug "No templates/prompts directory found, skipping Cursor rules generation"
    return 0
  fi
  
  # Create output directory
  mkdir -p "$output_dir"
  
  # Generate always-apply prompts (apply to all files)
  if [ -d "$prompts_dir/always-apply" ]; then
    for prompt_file in "$prompts_dir/always-apply"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      local basename=$(basename "$prompt_file" .md)
      local output_file="$output_dir/${basename}.mdc"
      
      # Determine description based on filename
      local description
      case "$basename" in
        vibesafe_general)
          description="VibeSafe General Development Guidelines - Best practices for working with VibeSafe projects"
          ;;
        vibesafe_update)
          description="VibeSafe Update Guide"
          ;;
        whats_next)
          description="VibeSafe What's Next Script - Project status summarizer for understanding project state and identifying pending tasks"
          ;;
        *)
          description="VibeSafe ${basename} guidance"
          ;;
      esac
      
      # Generate .mdc file with YAML frontmatter
      {
        echo "---"
        echo "description: $description"
        echo "globs: \"**/*\""
        echo "alwaysApply: true"
        echo "---"
        cat "$prompt_file"
      } > "$output_file"
      
      debug "Generated: $output_file"
    done
  fi
  
  # Generate context-specific prompts (apply to specific paths)
  if [ -d "$prompts_dir/context-specific" ]; then
    for prompt_file in "$prompts_dir/context-specific"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      local basename=$(basename "$prompt_file" .md)
      local output_file="$output_dir/${basename}.mdc"
      
      # Determine description and globs based on filename
      local description
      local globs
      case "$basename" in
        backlog)
          description="VibeSafe Backlog System - Task tracking and project management guidelines"
          globs="backlog/**/*.md"
          ;;
        cip)
          description="Code Improvement Plans (CIPs) - Structured process for planning and implementing significant code changes"
          globs="cip/**/*.md"
          ;;
        coe)
          description="VibeSafe Correction of Error (CoE) - Blameless post-incident process for governance and traceability failures"
          globs="coe/**/*.md"
          ;;
        requirements)
          description="VibeSafe Requirements - Defining WHAT needs to be built (outcomes), not HOW to build it (implementation)"
          globs="requirements/**/*.md"
          ;;
        tenets)
          description="VibeSafe Tenets - Guiding principles that inform project decision-making"
          globs="tenets/**/*.md"
          ;;
        *)
          description="VibeSafe ${basename} guidance"
          globs="${basename}/**/*.md"
          ;;
      esac
      
      # Generate .mdc file with YAML frontmatter
      {
        echo "---"
        echo "description: $description"
        echo "globs: $globs"
        echo "alwaysApply: true"
        echo "---"
        cat "$prompt_file"
      } > "$output_file"
      
      debug "Generated: $output_file"
    done
  fi
  
  echo "✅ Generated Cursor rules in $output_dir"
}

# Markers delimiting the VibeSafe-managed part of a shared context file
# (CLAUDE.md, AGENTS.md, .github/copilot-instructions.md). Text outside the
# markers belongs to the user and is never modified.
VIBESAFE_SECTION_BEGIN="<!-- BEGIN VIBESAFE MANAGED SECTION (regenerated on install; edit outside it) -->"
VIBESAFE_SECTION_END="<!-- END VIBESAFE MANAGED SECTION -->"

# Write generated content into a context file without losing user content.
#   $1 file holding the generated content   $2 target file
#   $3 first line of files written by installers that predate the markers
# - missing or empty target: create it
# - one marked section:      replace only that section
# - incomplete markers:      warn and leave the file alone
# - pre-marker VibeSafe file: back it up, then replace it
# - anything else:           keep it and append the section
write_managed_section() {
  local content_file="$1" target="$2" legacy_header="$3"
  local section merged begins ends begin_line end_line
  section="$(mktemp)"
  merged="$(mktemp)"
  {
    echo "$VIBESAFE_SECTION_BEGIN"
    cat "$content_file"
    echo "$VIBESAFE_SECTION_END"
  } > "$section"

  if [ ! -s "$target" ]; then
    cat "$section" > "$merged"
  else
    # tr: tolerate files checked out with CRLF line endings
    begins=$(tr -d '\r' < "$target" | grep -Fxn -e "$VIBESAFE_SECTION_BEGIN" | cut -d: -f1)
    ends=$(tr -d '\r' < "$target" | grep -Fxn -e "$VIBESAFE_SECTION_END" | cut -d: -f1)
    begin_line="${begins%%[!0-9]*}"
    end_line="${ends%%[!0-9]*}"

    if [ -n "$begins$ends" ]; then
      # Exactly one BEGIN followed by exactly one END, or we do not touch it
      if [ -z "$begins" ] || [ -z "$ends" ] || [ "$begins" != "$begin_line" ] ||
         [ "$ends" != "$end_line" ] || [ "$begin_line" -ge "$end_line" ]; then
        echo -e "${YELLOW}Warning: $target has incomplete or repeated VibeSafe markers; left unchanged.${NC}"
        echo "Restore one BEGIN/END marker pair, or remove the markers, then reinstall."
        rm -f "$section" "$merged"
        return 0
      fi
      {
        awk -v n="$begin_line" 'NR < n' "$target"
        cat "$section"
        awk -v n="$end_line" 'NR > n' "$target"
      } > "$merged"
    elif [ "$(head -n 1 "$target" | tr -d '\r')" = "$legacy_header" ]; then
      # The user may have edited this file since it was generated, so keep a copy
      local backup="$target.pre-vibesafe-markers" n=1
      while [ -e "$backup" ]; do
        backup="$target.pre-vibesafe-markers.$n"
        n=$((n + 1))
      done
      if ! cp "$target" "$backup"; then
        echo -e "${YELLOW}Warning: could not back up $target; left unchanged.${NC}"
        rm -f "$section" "$merged"
        return 0
      fi
      echo "ℹ️  Previous $target saved as $backup (delete it if you had no edits of your own)"
      cat "$section" > "$merged"
    else
      # awk 1 adds a final newline if the user's file lacks one
      { awk 1 "$target"; echo ""; cat "$section"; } > "$merged"
      echo "ℹ️  Kept your existing $target and added a VibeSafe section at the end"
    fi
  fi

  # cat rather than mv, so symlinks and file permissions survive
  cat "$merged" > "$target"
  rm -f "$section" "$merged"
}

# Generate GitHub Copilot instructions
generate_copilot_prompts() {
  local base_dir="${1:-.}"
  local prompts_dir="$base_dir/templates/prompts"
  local target_file=".github/copilot-instructions.md"
  local output_file
  
  debug "Generating Copilot instructions from base prompts"
  
  # Check if prompts directory exists
  if [ ! -d "$prompts_dir" ]; then
    debug "No templates/prompts directory found, skipping Copilot instructions generation"
    return 0
  fi
  
  # Create output directory
  mkdir -p .github
  
  # Assemble in a temporary file, then merge into the target
  output_file="$(mktemp)"
  
  # Start the combined file with a header
  {
    echo "# VibeSafe Project Guidelines for GitHub Copilot"
    echo ""
    echo "This file provides context to GitHub Copilot about the VibeSafe project structure,"
    echo "development practices, and component-specific guidance."
    echo ""
    echo "---"
    echo ""
  } > "$output_file"
  
  # Add always-apply prompts first (general guidance)
  if [ -d "$prompts_dir/always-apply" ]; then
    for prompt_file in "$prompts_dir/always-apply"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      cat "$prompt_file" >> "$output_file"
      echo "" >> "$output_file"
      echo "---" >> "$output_file"
      echo "" >> "$output_file"
    done
  fi
  
  # Add context-specific prompts (component guidance)
  if [ -d "$prompts_dir/context-specific" ]; then
    for prompt_file in "$prompts_dir/context-specific"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      cat "$prompt_file" >> "$output_file"
      echo "" >> "$output_file"
      echo "---" >> "$output_file"
      echo "" >> "$output_file"
    done
  fi
  
  write_managed_section "$output_file" "$target_file" \
    "# VibeSafe Project Guidelines for GitHub Copilot"
  rm -f "$output_file"
  
  echo "✅ Generated Copilot instructions at $target_file"
}

# Generate Claude Code context files
generate_claude_context() {
  local base_dir="${1:-.}"
  local prompts_dir="$base_dir/templates/prompts"
  local target_file="CLAUDE.md"
  local output_file
  
  debug "Generating Claude Code project memory from base prompts"
  
  # Check if prompts directory exists
  if [ ! -d "$prompts_dir" ]; then
    debug "No templates/prompts directory found, skipping Claude context generation"
    return 0
  fi
  
  # Assemble in a temporary file, then merge into the target
  output_file="$(mktemp)"
  
  # Start the combined file with a header
  {
    echo "# VibeSafe Project Memory for Claude Code"
    echo ""
    echo "This file provides project context and guidelines to Claude Code (Anthropic's coding assistant)."
    echo "Claude will use this information to understand the VibeSafe project structure, development"
    echo "practices, and component-specific guidance."
    echo ""
    echo "---"
    echo ""
  } > "$output_file"
  
  # Add always-apply prompts first (general guidance)
  if [ -d "$prompts_dir/always-apply" ]; then
    for prompt_file in "$prompts_dir/always-apply"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      cat "$prompt_file" >> "$output_file"
      echo "" >> "$output_file"
      echo "---" >> "$output_file"
      echo "" >> "$output_file"
    done
  fi
  
  # Add context-specific prompts (component guidance)
  if [ -d "$prompts_dir/context-specific" ]; then
    for prompt_file in "$prompts_dir/context-specific"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      cat "$prompt_file" >> "$output_file"
      echo "" >> "$output_file"
      echo "---" >> "$output_file"
      echo "" >> "$output_file"
    done
  fi
  
  write_managed_section "$output_file" "$target_file" \
    "# VibeSafe Project Memory for Claude Code"
  rm -f "$output_file"
  
  echo "✅ Generated Claude Code project memory at $target_file"
}

# Generate Codex context files  
generate_codex_context() {
  local base_dir="${1:-.}"
  local prompts_dir="$base_dir/templates/prompts"
  local target_file="AGENTS.md"
  local output_file
  
  debug "Generating Codex project documentation from base prompts"
  
  # Check if prompts directory exists
  if [ ! -d "$prompts_dir" ]; then
    debug "No templates/prompts directory found, skipping Codex context generation"
    return 0
  fi
  
  # Assemble in a temporary file, then merge into the target
  output_file="$(mktemp)"
  
  # Start the combined file with a header
  {
    echo "# VibeSafe Project Documentation for Codex"
    echo ""
    echo "This file provides project context and guidelines to OpenAI Codex (and compatible AI coding assistants)."
    echo "The information below helps understand the VibeSafe project structure, development practices,"
    echo "and component-specific guidance."
    echo ""
    echo "---"
    echo ""
  } > "$output_file"
  
  # Add always-apply prompts first (general guidance)
  if [ -d "$prompts_dir/always-apply" ]; then
    for prompt_file in "$prompts_dir/always-apply"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      cat "$prompt_file" >> "$output_file"
      echo "" >> "$output_file"
      echo "---" >> "$output_file"
      echo "" >> "$output_file"
    done
  fi
  
  # Add context-specific prompts (component guidance)
  if [ -d "$prompts_dir/context-specific" ]; then
    for prompt_file in "$prompts_dir/context-specific"/*.md; do
      [ -f "$prompt_file" ] || continue
      
      cat "$prompt_file" >> "$output_file"
      echo "" >> "$output_file"
      echo "---" >> "$output_file"
      echo "" >> "$output_file"
    done
  fi
  
  write_managed_section "$output_file" "$target_file" \
    "# VibeSafe Project Documentation for Codex"
  rm -f "$output_file"
  
  echo "✅ Generated Codex project documentation at $target_file"
}

# Generate generic AI context (fallback)
generate_generic_context() {
  local base_dir="${1:-.}"
  debug "Generating generic context (stub - Phase 2 implementation pending)"
  
  # Phase 2: Generate .ai/context/*.md
  # ... generate from templates/prompts/
}

# ==============================================================================
# End Platform Adapter Functions
# ==============================================================================

# Function to generate AI prompts from project tenets (CIP-0012 Phase 2)
# Renamed from generate_tenet_cursor_rules() for platform independence
generate_tenet_ai_prompts() {
  local platform="${VIBESAFE_PLATFORM:-cursor}"
  
  echo "Generating AI prompts from project tenets for platform: $platform..."
  
  # Check if Python 3 is available
  if ! command_exists python3; then
    echo -e "${YELLOW}Warning: Python 3 is required for tenet processing but not found.${NC}"
    echo "AI prompts will not be generated from tenets."
    return 1
  fi
  
  # Check if tenets directory exists
  if [ ! -d "tenets" ]; then
    debug "No tenets directory found, skipping AI prompt generation"
    return 0
  fi
  
  # Check if combine_tenets.py exists
  if [ ! -f "tenets/combine_tenets.py" ]; then
    echo -e "${YELLOW}Warning: tenets/combine_tenets.py not found.${NC}"
    echo "AI prompts will not be generated from tenets."
    return 1
  fi
  
  # Only create Cursor directories and generate tenets if platform includes cursor
  if [ "$platform" = "cursor" ] || [ "$platform" = "all" ]; then
    # Create .cursor/rules directory if it doesn't exist (for backward compatibility)
    mkdir -p .cursor/rules
    
    # Clean up spurious cursor rules before generating new ones
    cleanup_spurious_cursor_rules
    
    # Run tenet processing with Python using new --generate-prompts flag
    if [ -d ".venv-vibesafe" ]; then
      debug "Using virtual environment for tenet processing"
      .venv-vibesafe/bin/python tenets/combine_tenets.py --generate-prompts --platform "$platform" --tenets-dir tenets --output-dir .cursor/rules
    else
      debug "Using system Python for tenet processing"
      python3 tenets/combine_tenets.py --generate-prompts --platform "$platform" --tenets-dir tenets --output-dir .cursor/rules
    fi
  fi
  
  if [ $? -eq 0 ]; then
    echo "✅ AI prompts generated from project tenets for $platform"
  else
    echo -e "${YELLOW}Warning: Failed to generate AI prompts from tenets${NC}"
  fi
}

# Legacy function name for backward compatibility
generate_tenet_cursor_rules() {
  debug "generate_tenet_cursor_rules() called - redirecting to generate_tenet_ai_prompts()"
  generate_tenet_ai_prompts
}

# Function to add VibeSafe gitignore protection
add_vibesafe_gitignore() {
  local gitignore_file="${1:-.gitignore}"
  local vibesafe_section="# VibeSafe System Files (Auto-added during installation)"
  
  debug "Adding VibeSafe gitignore protection to $gitignore_file"
  
  # Check if VibeSafe section already exists
  if [ -f "$gitignore_file" ] && grep -q "$vibesafe_section" "$gitignore_file" 2>/dev/null; then
    debug "VibeSafe gitignore section already exists, checking for missing entries"
    
    # Read existing entries and only add missing ones
    local missing_entries=()
    local current_entry=""
    
    while IFS= read -r line; do
      # Skip empty lines and comments (except section header)
      if [[ -z "$line" || "$line" == "#"* ]]; then
        continue
      fi
      
      current_entry="$line"
      if ! check_gitignore_coverage "$current_entry" "$gitignore_file"; then
        missing_entries+=("$current_entry")
      fi
    done < <(get_vibesafe_gitignore_entries | grep -v "^#" | grep -v "^$")
    
    # Add missing entries after the existing VibeSafe section
    if [ ${#missing_entries[@]} -gt 0 ]; then
      echo "Adding ${#missing_entries[@]} missing VibeSafe gitignore entries..."
      for entry in "${missing_entries[@]}"; do
        echo "$entry" >> "$gitignore_file"
        debug "Added missing entry: $entry"
      done
    else
      debug "All VibeSafe entries already covered"
    fi
  else
    # Add complete VibeSafe section
    echo "Setting up VibeSafe gitignore protection..."
    get_vibesafe_gitignore_entries >> "$gitignore_file"
    debug "Added complete VibeSafe gitignore section"
  fi
}

# Main installation function implementing Clean Installation Philosophy
install_vibesafe() {
  print_banner
  
  echo "Installing VibeSafe with Clean Installation Philosophy..."
  echo "📁 System files will be updated"
  echo "🛡️  User content will be preserved"
  echo ""
  
  # Check for ai-requirements migration
  check_ai_requirements_migration
  
  local temp_dir=""
  
  # Determine source of templates
  if [ -n "$VIBESAFE_TEMPLATES_DIR" ]; then
    debug "Using provided templates directory: $VIBESAFE_TEMPLATES_DIR"
    install_system_files "$VIBESAFE_TEMPLATES_DIR"
    
    # Copy user-facing scripts if they exist (system files)
    mkdir -p scripts
    if [ -f "$VIBESAFE_TEMPLATES_DIR/templates/scripts/whats_next.py" ]; then
      debug "Found What's Next script in templates"
      cp "$VIBESAFE_TEMPLATES_DIR/templates/scripts/whats_next.py" "scripts/whats_next.py"
    fi
    
    if [ -f "$VIBESAFE_TEMPLATES_DIR/templates/scripts/validate_vibesafe_structure.py" ]; then
      debug "Found validator script in templates"
      cp "$VIBESAFE_TEMPLATES_DIR/templates/scripts/validate_vibesafe_structure.py" "scripts/validate_vibesafe_structure.py"
    fi
    
    # Copy installation script (system file)
    if [ -f "$VIBESAFE_TEMPLATES_DIR/install-whats-next.sh" ]; then
      cp "$VIBESAFE_TEMPLATES_DIR/install-whats-next.sh" "install-whats-next.sh"
    fi
  elif [ "$VIBESAFE_SKIP_CLONE" = "true" ]; then
    debug "Skipping repository clone, using minimal system files"
    install_minimal_system_files
  else
    # Clone the repository
    temp_dir=$(mktemp -d)
    debug "Created temporary directory: $temp_dir"
    echo "Cloning VibeSafe repository..."
    
    if git clone --quiet "$VIBESAFE_REPO_URL" "$temp_dir"; then
      debug "Successfully cloned repository from $VIBESAFE_REPO_URL"
      install_system_files "$temp_dir"
      
      # Copy user-facing scripts if they exist (system files)
      mkdir -p scripts
      if [ -f "$temp_dir/templates/scripts/whats_next.py" ]; then
        debug "Found What's Next script in templates"
        cp "$temp_dir/templates/scripts/whats_next.py" "scripts/whats_next.py"
      fi
      
      if [ -f "$temp_dir/templates/scripts/validate_vibesafe_structure.py" ]; then
        debug "Found validator script in templates"
        cp "$temp_dir/templates/scripts/validate_vibesafe_structure.py" "scripts/validate_vibesafe_structure.py"
      fi
      
      # Copy installation script (system file)
      if [ -f "$temp_dir/install-whats-next.sh" ]; then
        cp "$temp_dir/install-whats-next.sh" "install-whats-next.sh"
      fi
    else
      debug "Failed to clone repository, using minimal system files"
      echo "Warning: Failed to clone repository, using minimal templates instead."
      install_minimal_system_files
    fi
  fi
  
  # ALWAYS PRESERVE: User content
  preserve_project_readme
  
  # PROTECT: Add VibeSafe gitignore protection
  add_vibesafe_gitignore
  
  # Setup What's Next script if requested (system file installation)
  if [ "$VIBESAFE_INSTALL_WHATS_NEXT" = "true" ]; then
    setup_whats_next
  fi
  
  # GENERATE: Create AI prompts from project tenets (CIP-0012 Phase 2 - platform independent)
  generate_tenet_ai_prompts
  
  # VALIDATE: Run VibeSafe structure validation (unless skipped)
  run_vibesafe_validation
  
  # Clean up temporary directory if we created one
  if [ -n "$temp_dir" ]; then
    rm -rf "$temp_dir"
    debug "Removed temporary directory"
  fi
  
  echo ""
  echo -e "${GREEN}🎉 VibeSafe has been successfully installed!${NC}"
  echo ""
  echo "For more information, visit: https://github.com/lawrennd/vibesafe"
  echo ""
  echo "Clean Installation Philosophy applied:"
  echo "✅ VibeSafe system files updated to latest version"
  echo "✅ User content preserved"
  echo "✅ VibeSafe gitignore protection enabled"
  echo "✅ Project tenets converted to AI prompts"
  
  # Report validation status
  if [ "$VALIDATION_RAN" = "true" ]; then
    echo "✅ VibeSafe structure validated"
  elif [ -f "scripts/validate_vibesafe_structure.py" ] && [ -n "$VALIDATION_SKIP_REASON" ]; then
    echo -e "${RED}❌ Validation not run: ${VALIDATION_SKIP_REASON}${NC}"
  fi
  
  # Report whats-next installation status
  if [ "$VIBESAFE_INSTALL_WHATS_NEXT" = "true" ]; then
    if [ -f "whats-next" ] && [ -f "scripts/whats_next.py" ]; then
      echo "✅ What's Next script installed"
    else
      echo -e "${RED}❌ What's Next script not installed${NC}"
    fi
  fi
  echo ""
  
  # Run whats-next automatically if installed
  if [ "$WHATS_NEXT_INSTALLED" = "true" ] && [ -f "whats-next" ]; then
    echo -e "${YELLOW}Running the 'What's Next' script...${NC}"
    echo ""
    ./whats-next
  else
    echo -e "${YELLOW}Next steps:${NC}"
    echo "1. Define your project tenets in the tenets/ directory"
    echo "2. Use the backlog to track tasks"
    echo "3. Document code improvements using CIPs"
    echo ""
  fi
  
  return 0
}

# Run the installation
install_vibesafe 