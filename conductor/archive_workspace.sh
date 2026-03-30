#!/bin/bash
set -e

echo "=== Conductor Flow: Workspace Archive ==="

# Clean up session files (they're gitignored anyway)
if [ -d "specs" ]; then
    find specs -type d -name "sessions" -exec rm -rf {} + 2>/dev/null || true
    find specs -type d -name "qa_debug_sessions" -exec rm -rf {} + 2>/dev/null || true
    echo "Cleaned session directories"
fi

# Clean up workspace-only directories
for dir in logs plans; do
    if [ -d "$dir" ]; then
        rm -rf "$dir"
        echo "Removed $dir/"
    fi
done

# Clean up common build artifacts
for dir in node_modules .venv venv __pycache__ .pytest_cache .next .nuxt dist build; do
    if [ -d "$dir" ]; then
        rm -rf "$dir"
        echo "Removed $dir/"
    fi
done

# Also clean nested venvs/node_modules in subdirectories
find . -maxdepth 3 -type d \( -name ".venv" -o -name "node_modules" -o -name "__pycache__" \) -exec rm -rf {} + 2>/dev/null || true

echo ""
echo "=== Archive Complete ==="
echo "Workspace cleaned. Learnings and specs preserved."
