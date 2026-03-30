#!/bin/bash
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

echo "=== Conductor Flow: Workspace Setup ==="

# =========================================================================
# Phase 1: Conductor framework setup (specs, learnings, docs)
# =========================================================================

echo ""
echo "--- Phase 1: Framework setup ---"

# Create spec directories
echo "Creating spec directories..."
mkdir -p specs/_general/sessions
mkdir -p specs/_templates/brainstorm

# Create learnings directories
echo "Creating learnings directories..."
mkdir -p learnings/raw
mkdir -p learnings/patterns

# Set up agent_docs if they don't exist
if [ ! -f "agent_docs/index.md" ]; then
    echo "Setting up agent_docs..."
    mkdir -p agent_docs
    echo "  agent_docs/ created — run /fill-docs to populate with project conventions"
else
    echo "  agent_docs/ already exists, skipping"
fi

# Set up CLAUDE.md from template if it doesn't exist
if [ ! -f "CLAUDE.md" ]; then
    if [ -f "CLAUDE.md.template" ]; then
        cp CLAUDE.md.template CLAUDE.md
        echo "  Created CLAUDE.md from template — fill in project-specific sections"
    fi
else
    echo "  CLAUDE.md already exists, skipping"
fi

# Create plans/ directory with templates
mkdir -p plans
if [ ! -f "plans/spec_doc.md" ]; then
    cat > plans/spec_doc.md << 'PLANEOF'
# Specification Document

## Overview
<!-- What are we building? Why? -->

## Requirements
<!-- Functional requirements -->

## Non-Functional Requirements
<!-- Performance, security, scalability -->

## Out of Scope
<!-- What we're NOT building -->
PLANEOF
    echo "  Created plans/spec_doc.md"
fi

if [ ! -f "plans/implementation_plan.md" ]; then
    cat > plans/implementation_plan.md << 'PLANEOF'
# Implementation Plan

## Approach
<!-- High-level approach -->

## Tasks
<!-- Ordered task list -->
- [ ] Task 1
- [ ] Task 2

## Files to Modify
<!-- Key files that will be changed -->

## Testing Strategy
<!-- How we'll verify the implementation -->
PLANEOF
    echo "  Created plans/implementation_plan.md"
fi

if [ ! -f "plans/progress_log.md" ]; then
    cat > plans/progress_log.md << 'PLANEOF'
# Progress Log

## Session Log
<!-- Append progress updates here -->

### [Date]
- What was done
- Blockers encountered
- Next steps
PLANEOF
    echo "  Created plans/progress_log.md"
fi

# Add generated directories to .gitignore if not already there
if [ -f ".gitignore" ]; then
    for pattern in "learnings/raw/" "specs/*/sessions/" "specs/*/qa_debug_sessions/" "logs/" "plans/"; do
        if ! grep -q "^${pattern}$" .gitignore 2>/dev/null; then
            echo "$pattern" >> .gitignore
            echo "  Added $pattern to .gitignore"
        fi
    done
fi

# Add logs/ and plans/ to .git/info/exclude (local-only, never committed)
if [ -d "$PROJECT_ROOT/.git" ] || [ -f "$PROJECT_ROOT/.git" ]; then
    if [ -f "$PROJECT_ROOT/.git" ]; then
        # Worktree: .git is a file
        WORKTREE_GIT_DIR=$(cat "$PROJECT_ROOT/.git" | sed 's/gitdir: //')
        COMMON_GIT_DIR=$(cd "$WORKTREE_GIT_DIR" && git rev-parse --git-common-dir)
        EXCLUDE_FILE="$COMMON_GIT_DIR/info/exclude"
    else
        EXCLUDE_FILE="$PROJECT_ROOT/.git/info/exclude"
    fi
    mkdir -p "$(dirname "$EXCLUDE_FILE")"
    touch "$EXCLUDE_FILE"
    for entry in "logs/" "plans/"; do
        if ! grep -q "^${entry}$" "$EXCLUDE_FILE" 2>/dev/null; then
            echo "$entry" >> "$EXCLUDE_FILE"
        fi
    done
    echo "  Added logs/ and plans/ to .git/info/exclude"
fi

# =========================================================================
# Phase 2: Project-specific setup (from project.sh)
# =========================================================================

PROJECT_CONF="$SCRIPT_DIR/project.sh"
if [ ! -f "$PROJECT_CONF" ]; then
    echo ""
    echo "--- Phase 2: Skipped (no conductor/project.sh found) ---"
    echo ""
    echo "=== Setup Complete ==="
    echo ""
    echo "Next steps:"
    echo "  1. Fill in CLAUDE.md with your project details"
    echo "  2. Edit conductor/project.sh to configure env, deps, and services"
    echo "  3. Run /fill-docs to populate agent_docs/"
    exit 0
fi

# Source project config
source "$PROJECT_CONF"

echo ""
echo "--- Phase 2: Project setup ($PROJECT_NAME) ---"

# -- Environment files --
if [ ${#ENV_FILES[@]} -gt 0 ]; then
    echo ""
    echo "Setting up environment files..."
    for entry in "${ENV_FILES[@]}"; do
        IFS=':' read -r example_src target_path <<< "$entry"

        if [ -f "$target_path" ] || [ -L "$target_path" ]; then
            echo "  $target_path already exists, skipping"
            continue
        fi

        # Strategy 1: Symlink from CONDUCTOR_ROOT_PATH if available
        if [ -n "$CONDUCTOR_ROOT_PATH" ] && [ -f "$CONDUCTOR_ROOT_PATH/$target_path" ]; then
            mkdir -p "$(dirname "$target_path")"
            ln -s "$CONDUCTOR_ROOT_PATH/$target_path" "$target_path"
            echo "  Symlinked $target_path from $CONDUCTOR_ROOT_PATH/"
            continue
        fi

        # Strategy 2: Copy from example and apply local overrides
        if [ -f "$example_src" ]; then
            mkdir -p "$(dirname "$target_path")"
            cp "$example_src" "$target_path"
            # Apply local dev overrides
            for override in "${ENV_LOCAL_OVERRIDES[@]}"; do
                sed -i '' "$override" "$target_path" 2>/dev/null || sed -i "$override" "$target_path"
            done
            echo "  Created $target_path from $example_src"
        else
            echo "  WARNING: $example_src not found, cannot create $target_path"
        fi
    done
fi

# -- Python environments --
if [ ${#PYTHON_ENVS[@]} -gt 0 ]; then
    echo ""
    echo "Setting up Python environments..."
    for entry in "${PYTHON_ENVS[@]}"; do
        IFS=':' read -r env_path install_method <<< "$entry"

        # Determine venv directory name
        if [ "$env_path" = "." ]; then
            venv_dir="venv"
            display_name="root"
        else
            venv_dir="$env_path/.venv"
            display_name="$env_path"
        fi

        if [ -d "$venv_dir" ]; then
            echo "  $display_name: venv already exists, skipping"
            continue
        fi

        echo "  $display_name: creating venv..."
        if [ "$env_path" != "." ]; then
            cd "$PROJECT_ROOT/$env_path"
        fi

        if command -v uv &> /dev/null && [ "$install_method" = "pyproject.toml" ]; then
            uv venv "${venv_dir##*/}" && uv sync
            echo "  $display_name: installed with uv"
        else
            python3 -m venv "$PROJECT_ROOT/$venv_dir"
            source "$PROJECT_ROOT/$venv_dir/bin/activate"
            if [ "$install_method" = "requirements.txt" ]; then
                pip install -q -r "$PROJECT_ROOT/$env_path/$install_method"
            elif [ "$install_method" = "pyproject.toml" ]; then
                pip install -q -e "$PROJECT_ROOT/$env_path[dev]" 2>/dev/null || pip install -q -e "$PROJECT_ROOT/$env_path"
            elif [ "$install_method" = "setup.py" ]; then
                pip install -q -e "$PROJECT_ROOT/$env_path"
            fi
            deactivate
            echo "  $display_name: installed with pip"
        fi

        cd "$PROJECT_ROOT"
    done
fi

# -- Node.js projects --
if [ ${#NODE_PROJECTS[@]} -gt 0 ]; then
    echo ""
    echo "Setting up Node.js projects..."
    for node_dir in "${NODE_PROJECTS[@]}"; do
        if [ ! -f "$node_dir/package.json" ]; then
            echo "  WARNING: $node_dir/package.json not found, skipping"
            continue
        fi
        echo "  $node_dir: installing dependencies..."
        cd "$PROJECT_ROOT/$node_dir"
        npm install --silent
        cd "$PROJECT_ROOT"
        echo "  $node_dir: done"
    done
fi

# -- Pre-commit hook --
if [ -n "$PRE_COMMIT_HOOK" ] && [ -f "$PRE_COMMIT_HOOK" ]; then
    echo ""
    echo "Installing pre-commit hook..."
    if [ -f "$PROJECT_ROOT/.git" ]; then
        # Worktree
        GIT_DIR=$(cat "$PROJECT_ROOT/.git" | sed 's/gitdir: //')
        MAIN_GIT_DIR=$(cd "$GIT_DIR" && git rev-parse --git-common-dir)
        HOOK_DST="$MAIN_GIT_DIR/hooks/pre-commit"
    elif [ -d "$PROJECT_ROOT/.git" ]; then
        HOOK_DST="$PROJECT_ROOT/.git/hooks/pre-commit"
    fi
    if [ -n "$HOOK_DST" ]; then
        mkdir -p "$(dirname "$HOOK_DST")"
        cp "$PRE_COMMIT_HOOK" "$HOOK_DST"
        chmod +x "$HOOK_DST"
        echo "  Installed pre-commit hook from $PRE_COMMIT_HOOK"
    fi
fi

# -- Post-setup hook --
if type post_setup &>/dev/null; then
    echo ""
    echo "Running post-setup..."
    post_setup
fi

# -- Logs directory --
mkdir -p logs

echo ""
echo "=== Setup Complete ==="
echo ""
echo "Next steps:"
echo "  1. Fill in CLAUDE.md with your project details"
echo "  2. Run conductor/run_dev.sh to start dev services"
echo "  3. Run /fill-docs to populate agent_docs/"
