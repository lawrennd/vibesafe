#!/usr/bin/env bats
# Tests for VibeSafe Clean Installation Philosophy (CIP-000E)
# Verifies: System files overwritten, User content preserved

# Store original directory before any tests run
ORIGINAL_DIR="$(pwd)"

# Setup file runs once before all tests
setup_file() {
  # Clone VibeSafe once to a shared location for tests that need it
  export VIBESAFE_SHARED_CLONE="$(mktemp -d)"
  local current_dir="$(pwd)"
  cd "$VIBESAFE_SHARED_CLONE"
  git clone --quiet https://github.com/lawrennd/vibesafe.git vibesafe-test-clone
  export VIBESAFE_TEST_TEMPLATES="$VIBESAFE_SHARED_CLONE/vibesafe-test-clone"
  cd "$current_dir"
}

# Cleanup after all tests
teardown_file() {
  if [ -n "$VIBESAFE_SHARED_CLONE" ] && [ -d "$VIBESAFE_SHARED_CLONE" ]; then
    rm -rf "$VIBESAFE_SHARED_CLONE"
  fi
}

setup() {
  # Create a temporary directory for testing
  TEST_DIR="$(mktemp -d)"
  
  # Store the path to the install script
  INSTALL_SCRIPT="${ORIGINAL_DIR}/scripts/install-minimal.sh"
  
  # Navigate to the test directory
  cd "$TEST_DIR"
}

teardown() {
  # Return to original directory
  cd "$ORIGINAL_DIR"
  
  # Clean up the test directory
  rm -rf "$TEST_DIR"
}

@test "Installation script exists and is executable" {
  [ -f "$INSTALL_SCRIPT" ]
  [ -x "$INSTALL_SCRIPT" ]
}

@test "Clean installation creates required directories" {
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Check that key directories were created
  [ -d "cip" ]
  [ -d "backlog" ]
  [ -d "tenets" ]
  [ -d "ai-requirements" ]
  [ -d "backlog/documentation" ]
  [ -d "backlog/features" ]
  [ -d "backlog/infrastructure" ]
  [ -d "backlog/bugs" ]
}

@test "Clean installation creates all system template files" {
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Check that all system template files were created
  [ -f "cip/README.md" ]
  [ -f "cip/cip_template.md" ]
  [ -f "backlog/README.md" ]
  [ -f "backlog/task_template.md" ]
  [ -f "tenets/README.md" ]
  [ -f "tenets/tenet_template.md" ]
  [ -f "ai-requirements/README.md" ]
}

@test "System files contain expected VibeSafe content" {
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Verify system files contain VibeSafe-specific content
  grep -q "Backlog System" "backlog/README.md"
  grep -q "Code Improvement Proposals" "cip/README.md"
  grep -q "Tenets" "tenets/README.md"
  grep -q "AI-Assisted Requirements" "ai-requirements/README.md"
}

@test "PRESERVE: Project README.md created when missing" {
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Check that project README.md exists and contains expected content
  [ -f "README.md" ]
  grep -q "VibeSafe" "README.md"
  grep -q "Project Structure" "README.md"
  grep -q "Getting Started" "README.md"
}

@test "PRESERVE: Existing project README.md is never touched" {
  # Create an existing README.md with unique content
  echo "# Existing Project" > README.md
  echo "This is a custom README that should be preserved." >> README.md
  echo "Last modified: $(date)" >> README.md
  
  # Store the checksum of the original README
  README_CHECKSUM=$(md5sum README.md | awk '{print $1}')
  
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Check that README.md still has the original content
  [ -f "README.md" ]
  
  # Verify checksum to ensure file wasn't modified
  NEW_CHECKSUM=$(md5sum README.md | awk '{print $1}')
  [ "$README_CHECKSUM" = "$NEW_CHECKSUM" ]
  
  # Also verify original text is present
  grep -q "Existing Project" "README.md"
  grep -q "custom README" "README.md"
}

@test "PRESERVE: Existing user tasks are never overwritten" {
  # Create some existing user tasks
  mkdir -p backlog/features
  echo "# Task: User Created Task" > "backlog/features/2025-07-26_user-task.md"
  echo "This is user content that should be preserved." >> "backlog/features/2025-07-26_user-task.md"
  
  # Store checksum
  TASK_CHECKSUM=$(md5sum "backlog/features/2025-07-26_user-task.md" | awk '{print $1}')
  
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Verify user task was preserved
  [ -f "backlog/features/2025-07-26_user-task.md" ]
  NEW_CHECKSUM=$(md5sum "backlog/features/2025-07-26_user-task.md" | awk '{print $1}')
  [ "$TASK_CHECKSUM" = "$NEW_CHECKSUM" ]
  grep -q "User Created Task" "backlog/features/2025-07-26_user-task.md"
}

@test "PRESERVE: Existing user CIPs are never overwritten" {
  # Create some existing user CIPs
  mkdir -p cip
  echo "# CIP-0001: User Created CIP" > "cip/cip0001.md"
  echo "This is user content that should be preserved." >> "cip/cip0001.md"
  
  # Store checksum
  CIP_CHECKSUM=$(md5sum "cip/cip0001.md" | awk '{print $1}')
  
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Verify user CIP was preserved
  [ -f "cip/cip0001.md" ]
  NEW_CHECKSUM=$(md5sum "cip/cip0001.md" | awk '{print $1}')
  [ "$CIP_CHECKSUM" = "$NEW_CHECKSUM" ]
  grep -q "User Created CIP" "cip/cip0001.md"
}

@test "VENV: Old VibeSafe .venv is migrated to .venv-vibesafe on first install" {
  # Create a mock old VibeSafe .venv (minimal with PyYAML)
  python3 -m venv .venv
  .venv/bin/pip install -q PyYAML python-frontmatter
  
  # Verify it looks like old VibeSafe venv
  [ -d ".venv" ]
  [ ! -d ".venv-vibesafe" ]
  
  # Copy whats-next script so migration logic runs
  mkdir -p scripts
  if [ -f "$ORIGINAL_DIR/templates/scripts/whats_next.py" ]; then
    cp "$ORIGINAL_DIR/templates/scripts/whats_next.py" scripts/whats_next.py
  fi
  
  # Run the installation script with whats-next enabled
  export VIBESAFE_SKIP_CLONE=true
  export VIBESAFE_INSTALL_WHATS_NEXT=true
  run bash "$INSTALL_SCRIPT"
  
  # Verify migration happened
  [ "$status" -eq 0 ]
  [ ! -d ".venv" ]  # Old venv should be removed
  [ -d ".venv-vibesafe" ]  # New venv should exist
  [ -f ".venv-vibesafe/bin/python" ]
}

@test "VENV: Project .venv (not VibeSafe) is preserved" {
  # Create a mock project venv with many packages (not VibeSafe)
  python3 -m venv .venv
  .venv/bin/pip install -q requests 2>/dev/null || true
  
  # Store python executable path
  PYTHON_PATH=$(ls .venv/bin/python* | head -1)
  [ -f "$PYTHON_PATH" ]
  
  # Copy whats-next script so migration logic runs
  mkdir -p scripts
  if [ -f "$ORIGINAL_DIR/templates/scripts/whats_next.py" ]; then
    cp "$ORIGINAL_DIR/templates/scripts/whats_next.py" scripts/whats_next.py
  fi
  
  # Run the installation script with whats-next enabled
  export VIBESAFE_SKIP_CLONE=true
  export VIBESAFE_INSTALL_WHATS_NEXT=true
  run bash "$INSTALL_SCRIPT"
  
  # Verify project .venv was preserved
  [ "$status" -eq 0 ]
  [ -d ".venv" ]  # Project venv should still exist
  [ -d ".venv-vibesafe" ]  # VibeSafe venv should be created separately
  [ -f "$PYTHON_PATH" ]  # Original python still there
}

@test "VENV: Small project .venv with PyYAML is preserved" {
  # A project venv can be small and include PyYAML without being VibeSafe's.
  python3 -m venv .venv
  .venv/bin/pip install -q PyYAML jsonschema

  mkdir -p scripts
  if [ -f "$ORIGINAL_DIR/templates/scripts/whats_next.py" ]; then
    cp "$ORIGINAL_DIR/templates/scripts/whats_next.py" scripts/whats_next.py
  fi

  export VIBESAFE_SKIP_CLONE=true
  export VIBESAFE_INSTALL_WHATS_NEXT=true
  run bash "$INSTALL_SCRIPT"

  [ "$status" -eq 0 ]
  [ -d ".venv" ]
  .venv/bin/python -c "import yaml, jsonschema"
  [ -d ".venv-vibesafe" ]
}

@test "VENV: Orphaned .venv warns but doesn't delete when .venv-vibesafe exists" {
  # Create both venvs (simulating testing scenario)
  python3 -m venv .venv
  .venv/bin/pip install -q PyYAML python-frontmatter
  python3 -m venv .venv-vibesafe
  .venv-vibesafe/bin/pip install -q PyYAML python-frontmatter
  
  # Copy whats-next script so migration logic runs
  mkdir -p scripts
  if [ -f "$ORIGINAL_DIR/templates/scripts/whats_next.py" ]; then
    cp "$ORIGINAL_DIR/templates/scripts/whats_next.py" scripts/whats_next.py
  fi
  
  # Run the installation script with whats-next enabled
  export VIBESAFE_SKIP_CLONE=true
  export VIBESAFE_INSTALL_WHATS_NEXT=true
  run bash "$INSTALL_SCRIPT"
  
  # Verify both still exist (orphaned .venv not deleted)
  [ "$status" -eq 0 ]
  [ -d ".venv" ]  # Orphaned venv should still exist
  [ -d ".venv-vibesafe" ]  # Active venv should exist
  
  # Verify warning was shown
  [[ "$output" == *"orphaned"* ]] || [[ "$output" == *".venv"* ]]
}

@test "OVERWRITE: System files are always updated on reinstall" {
  # Run initial installation
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Modify a system file to simulate old version
  echo "# Old VibeSafe System File" > "backlog/README.md"
  echo "This should be overwritten." >> "backlog/README.md"
  
  # Store checksum to verify it changes
  OLD_CHECKSUM=$(md5sum "backlog/README.md" | awk '{print $1}')
  
  # Run installation again (reinstall)
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Verify system file was overwritten
  [ -f "backlog/README.md" ]
  NEW_CHECKSUM=$(md5sum "backlog/README.md" | awk '{print $1}')
  [ "$OLD_CHECKSUM" != "$NEW_CHECKSUM" ]
  
  # Verify it now contains proper VibeSafe content
  grep -q "Backlog System" "backlog/README.md"
  ! grep -q "Old VibeSafe System File" "backlog/README.md"
}

@test "OVERWRITE: Template files are always updated on reinstall" {
  # Run initial installation
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Modify template files to simulate old versions
  echo "# Old Template" > "backlog/task_template.md"
  echo "# Old CIP Template" > "cip/cip_template.md"
  
  # Run installation again
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Verify templates were overwritten with proper content
  [ -f "backlog/task_template.md" ]
  [ -f "cip/cip_template.md" ]
  ! grep -q "Old Template" "backlog/task_template.md"
  ! grep -q "Old CIP Template" "cip/cip_template.md"
}

@test "Installation works with custom templates directory" {
  # Create directory structure for custom templates
  mkdir -p "$TEST_DIR/custom_templates"
  mkdir -p "$TEST_DIR/custom_templates/templates"
  mkdir -p "$TEST_DIR/custom_templates/templates/backlog"
  mkdir -p "$TEST_DIR/custom_templates/templates/cip"
  mkdir -p "$TEST_DIR/custom_templates/templates/tenets"
  
  # Create custom template files
  echo "# Custom Backlog System v2.0" > "$TEST_DIR/custom_templates/templates/backlog/README.md"
  echo "# Custom CIP System v2.0" > "$TEST_DIR/custom_templates/templates/cip/README.md"
  echo "# Custom Tenets System v2.0" > "$TEST_DIR/custom_templates/templates/tenets/README.md"
  
  # Run the script with the custom templates directory
  VIBESAFE_TEMPLATES_DIR="$TEST_DIR/custom_templates" bash "$INSTALL_SCRIPT"
  
  # Verify that the custom templates were used
  [ -f "backlog/README.md" ]
  [ -f "cip/README.md" ]
  [ -f "tenets/README.md" ]
  grep -q "Custom Backlog System v2.0" "backlog/README.md"
  grep -q "Custom CIP System v2.0" "cip/README.md"
  grep -q "Custom Tenets System v2.0" "tenets/README.md"
}

@test "Installation script returns success status" {
  # Run the installation script and capture exit code
  export VIBESAFE_SKIP_CLONE=true
  run bash "$INSTALL_SCRIPT"
  
  # Check exit status
  [ "$status" -eq 0 ]
  
  # Check for clean installation philosophy message
  [[ "$output" == *"VibeSafe has been successfully installed"* ]]
  [[ "$output" == *"Clean Installation Philosophy"* ]]
  [[ "$output" == *"System files will be updated"* ]]
  [[ "$output" == *"User content will be preserved"* ]]
}

@test "Installation gracefully handles missing Python for What's Next" {
  # Temporarily hide Python to test fallback behavior
  export PATH="/usr/bin:/bin"  # Remove common Python paths
  export VIBESAFE_SKIP_CLONE=true
  
  run bash "$INSTALL_SCRIPT"
  
  # Should still succeed overall
  [ "$status" -eq 0 ]
  
  # Should warn about Python
  [[ "$output" == *"Warning"* ]] || [[ "$output" == *"Python"* ]]
}

@test "GENERATE: Cursor rules are created from project tenets" {
  # Create a test tenet file
  mkdir -p tenets/test
  cat > tenets/test/test-tenet.md << 'EOF'
## Tenet: test-tenet

**Title**: Test Tenet

**Description**: This is a test tenet for testing cursor rule generation.

**Quote**: *"Test quote for testing"*

**Examples**:
- Example 1: Test example
- Example 2: Another test example

**Counter-examples**:
- Counter-example 1: Bad test
- Counter-example 2: Another bad test

**Conflicts**:
- Can conflict with other tenets
- Resolution: Test resolution

**Version**: 1.0 (2025-07-28)
EOF

  # Copy the actual combine_tenets.py script for testing
  cp "$BATS_TEST_DIRNAME/../../templates/tenets/combine_tenets.py" tenets/combine_tenets.py

  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Check that cursor rules directory exists
  [ -d ".cursor/rules" ]
  
  # Check that the test tenet rule was generated
  [ -f ".cursor/rules/project_tenet_test-tenet.mdc" ]
  
  # Verify the generated rule contains expected content
  grep -q "Project Tenet: Test Tenet" ".cursor/rules/project_tenet_test-tenet.mdc"
  grep -q "This is a test tenet for testing cursor rule generation" ".cursor/rules/project_tenet_test-tenet.mdc"
  grep -q "Test quote for testing" ".cursor/rules/project_tenet_test-tenet.mdc"
  grep -q "Example 1: Test example" ".cursor/rules/project_tenet_test-tenet.mdc"
  grep -q "Counter-example 1: Bad test" ".cursor/rules/project_tenet_test-tenet.mdc"
}

@test "GENERATE: The tenet template is not turned into a rule" {
  mkdir -p tenets .cursor/rules
  cp "$BATS_TEST_DIRNAME/../../templates/tenets/tenet_template.md" tenets/tenet_template.md
  cp "$BATS_TEST_DIRNAME/../../templates/tenets/combine_tenets.py" tenets/combine_tenets.py
  # A rule left behind by an earlier install should be removed.
  echo "stale" > .cursor/rules/project_tenet_tenet_template.mdc

  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"

  [ ! -f ".cursor/rules/project_tenet_tenet_template.mdc" ]
}

@test "PRESERVE: Existing cursor rules are not overwritten" {
  # Create an existing cursor rule
  mkdir -p .cursor/rules
  cat > .cursor/rules/project_tenet_existing.mdc << 'EOF'
---
description: "Existing rule that should be preserved"
globs: "**/*"
alwaysApply: true
---

# Existing Rule

This rule should not be overwritten.
EOF

  # Store the checksum of the existing rule
  EXISTING_RULE_CHECKSUM=$(md5sum .cursor/rules/project_tenet_existing.mdc | awk '{print $1}')
  
  # Create a test tenet that would generate the same rule
  mkdir -p tenets/test
  cat > tenets/test/existing.md << 'EOF'
## Tenet: existing

**Title**: Existing Tenet

**Description**: This tenet would generate a rule that already exists.

**Version**: 1.0 (2025-07-28)
EOF

  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Check that the existing rule was preserved (same checksum)
  NEW_CHECKSUM=$(md5sum .cursor/rules/project_tenet_existing.mdc | awk '{print $1}')
  [ "$EXISTING_RULE_CHECKSUM" = "$NEW_CHECKSUM" ]
  
  # Verify the content is still the original
  grep -q "Existing rule that should be preserved" ".cursor/rules/project_tenet_existing.mdc"
  grep -q "This rule should not be overwritten" ".cursor/rules/project_tenet_existing.mdc"
}

@test "Debug mode provides detailed output" {
  export VIBESAFE_SKIP_CLONE=true
  export VIBESAFE_DEBUG=true
  
  run bash "$INSTALL_SCRIPT"
  
  [ "$status" -eq 0 ]
  [[ "$output" == *"[DEBUG]"* ]]
}

@test "VALIDATE: Validation runs by default during installation" {
  # Use shared clone to speed up test
  export VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR"
  export VIBESAFE_INSTALL_WHATS_NEXT=true
  
  # Run the installation script
  bash "$INSTALL_SCRIPT" > output.log 2>&1
  
  # Check that validation was attempted
  # Either it ran successfully, or showed validation status
  grep -q "validated" output.log || \
  grep -q "validation" output.log || \
  grep -q "Validation" output.log
}

@test "VALIDATE: Validation can be skipped with environment variable" {
  # Run the installation script with validation skipped
  VIBESAFE_SKIP_CLONE=true VIBESAFE_SKIP_VALIDATION=1 bash "$INSTALL_SCRIPT" > output.log 2>&1
  
  # Check that validation was NOT run
  ! grep -q "Validating VibeSafe structure" output.log
  ! grep -q "Found.*issue.*auto-fixed" output.log
}

@test "VALIDATE: Validation script is preserved if exists" {
  # Create a validation script
  mkdir -p scripts
  cat > scripts/validate_vibesafe_structure.py << 'EOF'
#!/usr/bin/env python3
"""Test validation script"""
print("Test validator")
exit(0)
EOF
  chmod +x scripts/validate_vibesafe_structure.py
  
  # Store checksum
  VALIDATOR_CHECKSUM=$(md5sum scripts/validate_vibesafe_structure.py | awk '{print $1}')
  
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT"
  
  # Validation script should still exist (it's a system file, gets overwritten in real install)
  [ -f "scripts/validate_vibesafe_structure.py" ]
}

@test "VALIDATE: Non-interactive mode skips validation prompt" {
  # Create a project with validation issues (missing frontmatter)
  mkdir -p backlog/features
  cat > backlog/features/2026-01-03_test-task.md << 'EOF'
# Test Task

This task has no YAML frontmatter and will fail validation.
EOF
  
  # Run installation in non-interactive mode (pipe input)
  echo "n" | VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT" > output.log 2>&1
  
  # Should detect non-interactive mode
  grep -q "Non-interactive mode detected" output.log || \
  ! grep -q "Apply automatic fixes?" output.log
}

@test "VALIDATE: Installation succeeds even if validation finds issues" {
  # Create a project with validation issues
  mkdir -p backlog/features
  cat > backlog/features/2026-01-03_test-task.md << 'EOF'
# Test Task

This task has no YAML frontmatter.
EOF
  
  # Run the installation script
  run bash -c "VIBESAFE_SKIP_CLONE=true bash '$INSTALL_SCRIPT' 2>&1"
  
  # Installation should still succeed (validation doesn't block)
  [ "$status" -eq 0 ]
  [[ "$output" == *"successfully installed"* ]]
}

@test "VALIDATE: Success message shows validation status" {
  # Copy the validation script to make it available
  mkdir -p scripts
  if [ -f "$ORIGINAL_DIR/scripts/validate_vibesafe_structure.py" ]; then
    cp "$ORIGINAL_DIR/scripts/validate_vibesafe_structure.py" scripts/
  fi
  
  # Run the installation script
  VIBESAFE_SKIP_CLONE=true bash "$INSTALL_SCRIPT" > output.log 2>&1
  
  # Success message should always appear
  grep -q "Clean Installation Philosophy applied" output.log
  
  # If validation ran, status should be shown
  # (Either validated successfully, or skipped, or found issues)
  grep -q "successfully installed" output.log
} 
@test "SCRIPTS: Both user-facing scripts are deployed" {
  # Use shared clone to speed up test
  export VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR"
  export VIBESAFE_INSTALL_WHATS_NEXT=true
  run bash "$INSTALL_SCRIPT"
  [ "$status" -eq 0 ]
  
  # Verify both scripts exist and are executable
  [ -f "scripts/whats_next.py" ]
  [ -x "scripts/whats_next.py" ]
  [ -f "scripts/validate_vibesafe_structure.py" ]
  [ -x "scripts/validate_vibesafe_structure.py" ]
  
  # Verify they have content (not empty)
  [ -s "scripts/whats_next.py" ]
  [ -s "scripts/validate_vibesafe_structure.py" ]
}

@test "SCRIPTS: Validator script works with .venv-vibesafe" {
  # Use shared clone to speed up test
  export VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR"
  export VIBESAFE_INSTALL_WHATS_NEXT=true
  bash "$INSTALL_SCRIPT"
  
  # Verify validator can be run
  [ -f "scripts/validate_vibesafe_structure.py" ]
  [ -d ".venv-vibesafe" ]
  
  # Run validator (should not crash)
  run .venv-vibesafe/bin/python scripts/validate_vibesafe_structure.py --help
  [ "$status" -eq 0 ]
  # Check for any validation-related output
  [[ "$output" == *"validation"* ]] || [[ "$output" == *"Validation"* ]] || [[ "$output" == *"usage"* ]]
}

@test "DOGFOOD: templates/ not added to gitignore in VibeSafe repo" {
  # Simulate VibeSafe repo structure
  mkdir -p templates/.cursor/rules
  mkdir -p templates/scripts
  touch templates/scripts/whats_next.py
  
  export VIBESAFE_SKIP_CLONE=true
  bash "$INSTALL_SCRIPT"
  
  # Verify templates/ is NOT in gitignore (dogfood detection)
  if [ -f ".gitignore" ]; then
    ! grep -q "^templates/$" .gitignore
  fi
}

@test "DOGFOOD: templates/ added to gitignore in user projects" {
  # Regular user project (no templates/ structure)
  export VIBESAFE_SKIP_CLONE=true
  bash "$INSTALL_SCRIPT"
  
  # Verify templates/ IS in gitignore
  [ -f ".gitignore" ]
  grep -q "^templates/$" .gitignore
}

# ==============================================================================
# CIP-0012: AI Assistant Framework Independence Tests
# ==============================================================================
# Note: These tests use local templates (ORIGINAL_DIR) because CIP-0012
# added templates/prompts/ which isn't in the GitHub clone yet.

@test "CIP-0012: Cursor rules are generated by default" {
  # Run installation with default settings using local templates
  VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Cursor rules directory exists
  [ -d ".cursor/rules" ]
  
  # Verify core base prompts were generated
  [ -f ".cursor/rules/vibesafe_general.mdc" ]
  [ -f ".cursor/rules/backlog.mdc" ]
  [ -f ".cursor/rules/cip.mdc" ]
  
  # Verify at least 3 cursor rule files exist
  RULE_COUNT=$(ls -1 .cursor/rules/*.mdc 2>/dev/null | wc -l)
  [ "$RULE_COUNT" -ge 3 ]
  
  # Verify they contain expected content
  grep -q "Git Operations - Surgical Precision Required" ".cursor/rules/vibesafe_general.mdc"
  grep -q "Code Improvement Plans" ".cursor/rules/cip.mdc"
}

@test "CIP-0012: Cursor rules have proper YAML frontmatter" {
  VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Check that Cursor rules have required frontmatter
  [ -f ".cursor/rules/vibesafe_general.mdc" ]
  grep -q "^---$" ".cursor/rules/vibesafe_general.mdc"
  grep -q "^description:" ".cursor/rules/vibesafe_general.mdc"
  grep -q "^globs:" ".cursor/rules/vibesafe_general.mdc"
  grep -q "^alwaysApply:" ".cursor/rules/vibesafe_general.mdc"
}

@test "CIP-0012: All platforms generated with VIBESAFE_PLATFORM=all" {
  # Run installation with all platforms
  VIBESAFE_PLATFORM=all VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify all platform files exist
  [ -d ".cursor/rules" ]
  [ -f ".github/copilot-instructions.md" ]
  [ -f "CLAUDE.md" ]
  [ -f "AGENTS.md" ]
  
  # Verify Cursor has multiple files
  [ -f ".cursor/rules/vibesafe_general.mdc" ]
  [ -f ".cursor/rules/cip.mdc" ]
  
  # Verify other platforms are single combined files
  [ -f ".github/copilot-instructions.md" ]
  [ -f "CLAUDE.md" ]
  [ -f "AGENTS.md" ]
}

@test "CIP-0012: VIBESAFE_PLATFORM=cursor generates only Cursor files" {
  VIBESAFE_PLATFORM=cursor VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Cursor files exist
  [ -d ".cursor/rules" ]
  [ -f ".cursor/rules/vibesafe_general.mdc" ]
  
  # Verify other platforms were NOT generated
  [ ! -f ".github/copilot-instructions.md" ]
  [ ! -f "CLAUDE.md" ]
  [ ! -f "AGENTS.md" ]
}

@test "CIP-0012: VIBESAFE_PLATFORM=copilot generates only Copilot files" {
  VIBESAFE_PLATFORM=copilot VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Copilot file exists
  [ -f ".github/copilot-instructions.md" ]
  
  # Verify it has content
  grep -q "VibeSafe Project Guidelines" ".github/copilot-instructions.md"
  grep -q "Git Operations - Surgical Precision Required" ".github/copilot-instructions.md"
  
  # Verify other platforms were NOT generated (check for actual rule files, not just directory)
  CURSOR_RULE_COUNT=$(ls -1 .cursor/rules/*.mdc 2>/dev/null | wc -l)
  [ "$CURSOR_RULE_COUNT" -eq 0 ]
  [ ! -f "CLAUDE.md" ]
  [ ! -f "AGENTS.md" ]
}

@test "CIP-0012: VIBESAFE_PLATFORM=claude generates only Claude files" {
  VIBESAFE_PLATFORM=claude VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Claude file exists
  [ -f "CLAUDE.md" ]
  
  # Verify it has content
  grep -q "VibeSafe Project Memory" "CLAUDE.md"
  grep -q "Git Operations - Surgical Precision Required" "CLAUDE.md"
  
  # Verify other platforms were NOT generated (check for actual rule files, not just directory)
  CURSOR_RULE_COUNT=$(ls -1 .cursor/rules/*.mdc 2>/dev/null | wc -l)
  [ "$CURSOR_RULE_COUNT" -eq 0 ]
  [ ! -f ".github/copilot-instructions.md" ]
  [ ! -f "AGENTS.md" ]
}

@test "CIP-0012: VIBESAFE_PLATFORM=codex generates only Codex files" {
  VIBESAFE_PLATFORM=codex VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Codex file exists
  [ -f "AGENTS.md" ]
  
  # Verify it has content
  grep -q "VibeSafe Project Documentation for" "AGENTS.md"
  grep -q "Git Operations - Surgical Precision Required" "AGENTS.md"
  
  # Verify other platforms were NOT generated (check for actual rule files, not just directory)
  CURSOR_RULE_COUNT=$(ls -1 .cursor/rules/*.mdc 2>/dev/null | wc -l)
  [ "$CURSOR_RULE_COUNT" -eq 0 ]
  [ ! -f ".github/copilot-instructions.md" ]
  [ ! -f "CLAUDE.md" ]
}

@test "CIP-0012: Content consistency across platforms" {
  VIBESAFE_PLATFORM=all VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify all files contain core VibeSafe content
  grep -q "Git Operations - Surgical Precision Required" ".cursor/rules/vibesafe_general.mdc"
  grep -q "Git Operations - Surgical Precision Required" ".github/copilot-instructions.md"
  grep -q "Git Operations - Surgical Precision Required" "CLAUDE.md"
  grep -q "Git Operations - Surgical Precision Required" "AGENTS.md"
  
  # Verify CIP guidance is present in all platforms
  grep -q "Code Improvement Plans" ".cursor/rules/cip.mdc"
  grep -q "Code Improvement Plans" ".github/copilot-instructions.md"
  grep -q "Code Improvement Plans" "CLAUDE.md"
  grep -q "Code Improvement Plans" "AGENTS.md"
}

@test "CIP-0012: Platform files are non-empty and properly sized" {
  VIBESAFE_PLATFORM=all VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify files exist and are not empty
  [ -s ".github/copilot-instructions.md" ]
  [ -s "CLAUDE.md" ]
  [ -s "AGENTS.md" ]
  
  # Verify they're reasonably large (should be at least 10KB each)
  # Using wc -c for byte count
  COPILOT_SIZE=$(wc -c < ".github/copilot-instructions.md")
  CLAUDE_SIZE=$(wc -c < "CLAUDE.md")
  AGENTS_SIZE=$(wc -c < "AGENTS.md")
  
  [ "$COPILOT_SIZE" -gt 10000 ]
  [ "$CLAUDE_SIZE" -gt 10000 ]
  [ "$AGENTS_SIZE" -gt 10000 ]
}

@test "CIP-0012: Backward compatibility - default generates Cursor rules" {
  # Run without specifying platform (should default to 'all')
  VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Cursor rules still generated (backward compatibility)
  [ -d ".cursor/rules" ]
  [ -f ".cursor/rules/vibesafe_general.mdc" ]
  [ -f ".cursor/rules/cip.mdc" ]
  [ -f ".cursor/rules/backlog.mdc" ]
  
  # Should also generate other platforms by default
  [ -f ".github/copilot-instructions.md" ]
  [ -f "CLAUDE.md" ]
  [ -f "AGENTS.md" ]
}

@test "CIP-0012: Platform-specific directories in gitignore" {
  VIBESAFE_PLATFORM=all VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify all platform directories are in gitignore
  [ -f ".gitignore" ]
  grep -q "^\.cursor/rules/$" ".gitignore"
  grep -q "^\.github/copilot-instructions\.md$" ".gitignore"
  grep -q "^CLAUDE\.md$" ".gitignore"
  grep -q "^AGENTS\.md$" ".gitignore"
}

@test "CIP-0012: Platform files are marked as system files in gitignore" {
  VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  [ -f ".gitignore" ]
  
  # Verify gitignore has AI context section
  grep -q "# AI context files" ".gitignore" || \
  grep -q "# VibeSafe System Files" ".gitignore"
  
  # Verify platform files are listed
  grep -q "\.cursor/rules/" ".gitignore"
  grep -q "copilot-instructions\.md" ".gitignore"
  grep -q "CLAUDE\.md" ".gitignore"
  grep -q "AGENTS\.md" ".gitignore"
}

@test "CIP-0012: Copilot file has proper header" {
  VIBESAFE_PLATFORM=copilot VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Copilot file has appropriate header containing VibeSafe
  head -10 ".github/copilot-instructions.md" | grep -qi "VibeSafe"
}

@test "CIP-0012: Claude file has proper header" {
  VIBESAFE_PLATFORM=claude VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Claude file has appropriate header containing VibeSafe
  head -10 "CLAUDE.md" | grep -qi "VibeSafe"
}

@test "CIP-0012: Codex file has proper header" {
  VIBESAFE_PLATFORM=codex VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify Codex file has appropriate header containing VibeSafe
  head -10 "AGENTS.md" | grep -qi "VibeSafe"
}

@test "CIP-0012: Invalid platform falls back to generic context" {
  # Test with invalid platform name
  run bash -c "VIBESAFE_PLATFORM=invalid VIBESAFE_TEMPLATES_DIR='$VIBESAFE_TEST_TEMPLATES' bash '$INSTALL_SCRIPT' 2>&1"
  
  # Should complete successfully with warning
  [ "$status" -eq 0 ]
  [[ "$output" == *"Warning"* ]] || [[ "$output" == *"Unknown platform"* ]]
}

@test "CIP-0012: Platform generation preserves existing user content" {
  # Create some user content first
  echo "# My Project" > README.md
  mkdir -p cip
  echo "# My CIP" > cip/cip0001.md
  
  # Run installation with all platforms
  VIBESAFE_PLATFORM=all VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
  
  # Verify user content was preserved
  [ -f "README.md" ]
  grep -q "My Project" "README.md"
  [ -f "cip/cip0001.md" ]
  grep -q "My CIP" "cip/cip0001.md"
  
  # Verify platform files were still generated
  [ -f ".github/copilot-instructions.md" ]
  [ -f "CLAUDE.md" ]
  [ -f "AGENTS.md" ]
}

# Shared context files: user content must survive installation
# (backlog/bugs/2026-12-23_installer-overwrites-claude-agents-md.md)

CONTEXT_FILES="CLAUDE.md AGENTS.md .github/copilot-instructions.md"
SECTION_BEGIN="<!-- BEGIN VIBESAFE MANAGED SECTION"
SECTION_END="<!-- END VIBESAFE MANAGED SECTION -->"

install_all_platforms() {
  VIBESAFE_PLATFORM=all VIBESAFE_INSTALL_WHATS_NEXT=false \
    VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" bash "$INSTALL_SCRIPT"
}

@test "Context files: existing user content is kept and a VibeSafe section added" {
  mkdir -p .github
  for f in $CONTEXT_FILES; do
    printf '# My notes\nno trailing newline' > "$f"
  done
  
  install_all_platforms
  
  for f in $CONTEXT_FILES; do
    [ "$(sed -n 1p "$f")" = "# My notes" ]
    [ "$(sed -n 2p "$f")" = "no trailing newline" ]
    [ "$(grep -c "$SECTION_BEGIN" "$f")" -eq 1 ]
    [ "$(grep -c "$SECTION_END" "$f")" -eq 1 ]
    grep -q "Code Improvement Plans" "$f"
  done
}

@test "Context files: reinstall is idempotent and refreshes only the marked section" {
  install_all_platforms
  for f in $CONTEXT_FILES; do
    { echo "ABOVE"; sed 's/Code Improvement Plans/STALE TEXT/' "$f"; echo "BELOW"; } > edited
    cat edited > "$f"
  done
  
  install_all_platforms
  
  for f in $CONTEXT_FILES; do
    [ "$(head -n 1 "$f")" = "ABOVE" ]
    [ "$(tail -n 1 "$f")" = "BELOW" ]
    ! grep -q "STALE TEXT" "$f" || return 1
    grep -q "Code Improvement Plans" "$f"
    cp "$f" "$(basename "$f").first"
  done
  
  install_all_platforms
  
  for f in $CONTEXT_FILES; do
    cmp "$f" "$(basename "$f").first"
  done
}

@test "Context files: pre-marker VibeSafe files are backed up and replaced" {
  mkdir -p .github
  printf '# VibeSafe Project Memory for Claude Code\nMY EDIT\n' > CLAUDE.md
  printf '# VibeSafe Project Documentation for Codex\nMY EDIT\n' > AGENTS.md
  printf '# VibeSafe Project Guidelines for GitHub Copilot\nMY EDIT\n' > .github/copilot-instructions.md
  echo "older backup" > CLAUDE.md.pre-vibesafe-markers
  
  install_all_platforms
  
  for f in $CONTEXT_FILES; do
    ! grep -q "MY EDIT" "$f" || return 1
    [ "$(grep -c "$SECTION_BEGIN" "$f")" -eq 1 ]
  done
  grep -q "older backup" CLAUDE.md.pre-vibesafe-markers
  grep -q "MY EDIT" CLAUDE.md.pre-vibesafe-markers.1
  grep -q "MY EDIT" AGENTS.md.pre-vibesafe-markers
  grep -q "MY EDIT" .github/copilot-instructions.md.pre-vibesafe-markers
}

@test "Context files: damaged markers leave the file unchanged with a warning" {
  install_all_platforms
  grep -v "$SECTION_END" CLAUDE.md > damaged
  cat damaged > CLAUDE.md
  
  run install_all_platforms
  
  [ "$status" -eq 0 ]
  [[ "$output" == *"incomplete or repeated VibeSafe markers"* ]]
  cmp CLAUDE.md damaged
}

@test "Context files: CRLF files are updated in place" {
  install_all_platforms
  { echo "MINE"; cat CLAUDE.md; } | awk '{printf "%s\r\n", $0}' > crlf
  cat crlf > CLAUDE.md
  
  install_all_platforms
  
  [ "$(grep -c "$SECTION_BEGIN" CLAUDE.md)" -eq 1 ]
  head -n 1 CLAUDE.md | grep -q "MINE"
}

@test "Context files: CLAUDE.md symlinked to AGENTS.md stays a link with one section" {
  echo "# Shared notes" > AGENTS.md
  ln -s AGENTS.md CLAUDE.md
  
  install_all_platforms
  
  [ -L CLAUDE.md ]
  [ "$(head -n 1 AGENTS.md)" = "# Shared notes" ]
  [ "$(grep -c "$SECTION_BEGIN" AGENTS.md)" -eq 1 ]
}

@test "CIP-001C: Generated .gitignore ignores both directory and symlinked .venv-vibesafe" {
  git init -q -b main
  VIBESAFE_SKIP_CLONE=true VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" VIBESAFE_INSTALL_WHATS_NEXT=false bash "$INSTALL_SCRIPT"

  grep -Fxq ".venv-vibesafe" .gitignore
  ! grep -Fxq ".venv-vibesafe/" .gitignore || return 1

  local shared_venv
  shared_venv="$(mktemp -d)"
  rm -rf .venv-vibesafe
  ln -s "$shared_venv" .venv-vibesafe
  git check-ignore -q .venv-vibesafe
  rm -rf "$shared_venv"
}

@test "Generated .gitignore covers requirements system files but not user requirements" {
  git init -q -b main
  VIBESAFE_SKIP_CLONE=true VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" VIBESAFE_INSTALL_WHATS_NEXT=false bash "$INSTALL_SCRIPT"

  # Every file the installer copies must be ignored, including future additions
  local template
  for template in "$ORIGINAL_DIR"/templates/requirements/*; do
    [ -f "requirements/$(basename "$template")" ]
    git check-ignore -q "requirements/$(basename "$template")"
  done

  echo "mine" > requirements/req0001_my-requirement.md
  ! git check-ignore -q requirements/req0001_my-requirement.md || return 1
}

@test "Re-install adds missing requirements entries to an existing .gitignore once" {
  git init -q -b main
  printf '%s\n' "# VibeSafe System Files (Auto-added during installation)" "cip/README.md" > .gitignore

  for _ in 1 2; do
    VIBESAFE_SKIP_CLONE=true VIBESAFE_TEMPLATES_DIR="$ORIGINAL_DIR" VIBESAFE_INSTALL_WHATS_NEXT=false bash "$INSTALL_SCRIPT"
  done

  [ "$(grep -Fxc "requirements/README.md" .gitignore)" -eq 1 ]
  [ "$(grep -Fxc "requirements/requirement_template.md" .gitignore)" -eq 1 ]
}

@test "CIP-001C: Pre-commit hook in a worktree uses main checkout .venv-vibesafe before poetry" {
  mkdir -p main-repo/templates/scripts fakebin
  git -C main-repo init -q -b main
  git -C main-repo config user.name "Test Human"
  git -C main-repo config user.email "test@example.invalid"
  git -C main-repo config commit.gpgsign false

  echo "# validator placeholder" > main-repo/templates/scripts/validate_vibesafe_structure.py
  git -C main-repo add templates/scripts/validate_vibesafe_structure.py
  git -C main-repo commit -q -m "initial"

  mkdir -p main-repo/.venv-vibesafe/bin
  cat > main-repo/.venv-vibesafe/bin/python << 'EOF'
#!/bin/sh
echo "Validation PASSED"
exit 0
EOF
  chmod +x main-repo/.venv-vibesafe/bin/python

  cat > fakebin/poetry << 'EOF'
#!/bin/sh
echo "POETRY_CALLED"
exit 1
EOF
  chmod +x fakebin/poetry

  cp "$ORIGINAL_DIR/templates/git-hooks/pre-commit" main-repo/.git/hooks/pre-commit
  chmod +x main-repo/.git/hooks/pre-commit

  git -C main-repo worktree add -q -b cip0001-test "$TEST_DIR/wt"
  [ ! -e "$TEST_DIR/wt/.venv-vibesafe" ]

  PATH="$TEST_DIR/fakebin:$PATH" run git -C "$TEST_DIR/wt" commit --allow-empty -m "commit from worktree"
  [ "$status" -eq 0 ]
  [[ "$output" == *"Validation passed"* ]]
  [[ "$output" != *"POETRY_CALLED"* ]]
}

