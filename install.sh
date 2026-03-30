#!/bin/bash
set -e

# conductor-flow installer
# Copies conductor-flow files into an existing project

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${1:-.}"

echo "=== Installing conductor-flow ==="
echo "Source: $SCRIPT_DIR"
echo "Target: $TARGET_DIR"
echo ""

# Ensure target exists
if [ ! -d "$TARGET_DIR" ]; then
    echo "Error: Target directory $TARGET_DIR does not exist"
    exit 1
fi

# Function to copy without overwriting
safe_copy() {
    local src="$1"
    local dst="$2"

    if [ -f "$dst" ]; then
        echo "  SKIP (exists): $dst"
        # Save a reference copy for manual merge
        local backup="${dst}.conductor-flow"
        cp "$src" "$backup"
        echo "  SAVED: $backup (for manual merge)"
    else
        mkdir -p "$(dirname "$dst")"
        cp "$src" "$dst"
        echo "  COPY: $dst"
    fi
}

# Function to copy directory recursively without overwriting
safe_copy_dir() {
    local src_dir="$1"
    local dst_dir="$2"

    find "$src_dir" -type f | while read -r src_file; do
        local rel_path="${src_file#$src_dir/}"
        safe_copy "$src_file" "$dst_dir/$rel_path"
    done
}

# Copy .claude/ structure
echo "Installing .claude/ skills, agents, commands, rules, hooks..."
safe_copy_dir "$SCRIPT_DIR/.claude" "$TARGET_DIR/.claude"

# Copy spec templates
echo ""
echo "Installing spec templates..."
safe_copy_dir "$SCRIPT_DIR/specs" "$TARGET_DIR/specs"

# Create learnings directories
echo ""
echo "Setting up learnings..."
mkdir -p "$TARGET_DIR/learnings/raw"
mkdir -p "$TARGET_DIR/learnings/patterns"
safe_copy "$SCRIPT_DIR/learnings/README.md" "$TARGET_DIR/learnings/README.md"

# Copy agent_docs (convention docs with playbook patterns)
echo ""
echo "Installing agent_docs..."
mkdir -p "$TARGET_DIR/agent_docs"
safe_copy_dir "$SCRIPT_DIR/agent_docs" "$TARGET_DIR/agent_docs"

# Copy conductor scripts
echo ""
echo "Installing conductor scripts..."
mkdir -p "$TARGET_DIR/conductor"
safe_copy_dir "$SCRIPT_DIR/conductor" "$TARGET_DIR/conductor"
chmod +x "$TARGET_DIR/conductor/"*.sh 2>/dev/null || true

# Copy conductor.json (Conductor app config)
safe_copy "$SCRIPT_DIR/conductor.json" "$TARGET_DIR/conductor.json"

# Copy CLAUDE.md template
echo ""
echo "Installing CLAUDE.md template..."
safe_copy "$SCRIPT_DIR/CLAUDE.md.template" "$TARGET_DIR/CLAUDE.md.template"

# Activate settings — copy template as settings.json so hooks actually run
if [ -f "$SCRIPT_DIR/.claude/settings.json.template" ]; then
    safe_copy "$SCRIPT_DIR/.claude/settings.json.template" "$TARGET_DIR/.claude/settings.json"
fi

echo ""
echo "=== Installation Complete ==="
echo ""
echo "Next steps:"
echo "  1. Copy CLAUDE.md.template to CLAUDE.md and fill in project details"
echo "  2. Run conductor/setup_workspace.sh to initialize workspace"
echo "  3. Run /fill-docs to populate agent_docs/ with your project's conventions"
echo "  4. Review hooks in .claude/settings.json and adjust permissions as needed"
