#!/bin/bash
# =============================================================================
# Project Configuration for Conductor Workspace Scripts
# =============================================================================
# This file is sourced by setup_workspace.sh and run_dev.sh.
# Customize it for your project's environment, dependencies, and services.
#
# Copy this template and edit the values below. Uncomment what you need.
# =============================================================================

PROJECT_NAME="my-project"

# =============================================================================
# Environment Files
# =============================================================================
# Managed by setup_workspace.sh. Strategy:
#   1. If CONDUCTOR_ROOT_PATH has the file, symlink to it (shared secrets)
#   2. Otherwise, copy from .env.example and apply local overrides
#
# Format: "example_source:target_path"
ENV_FILES=(
    # ".env.example:.env"
    # "services/worker/.env.example:services/worker/.env"
)

# Sed replacements applied to .env copies (local dev overrides)
# Only applied when copying from .env.example, not when symlinking
# Format: "sed_expression"
ENV_LOCAL_OVERRIDES=(
    # "s/DB_NAME=prod_db/DB_NAME=dev_db/"
    # "s|API_URL=https://api.example.com|API_URL=http://localhost:8000|"
)

# =============================================================================
# Python Environments
# =============================================================================
# Format: "path:install_method"
#   path           — directory containing the Python project (. for root)
#   install_method — "requirements.txt", "pyproject.toml", or "setup.py"
#
# Uses uv if available, falls back to pip.
PYTHON_ENVS=(
    # ".:requirements.txt"
    # "services/worker:pyproject.toml"
)

# =============================================================================
# Node.js Projects
# =============================================================================
# Directories containing package.json to run npm install in
NODE_PROJECTS=(
    # "frontend"
    # "."
)

# =============================================================================
# Pre-commit Hook
# =============================================================================
# Path to a pre-commit hook script to install (relative to project root)
# Set to "" to skip pre-commit hook installation
PRE_COMMIT_HOOK=""
# PRE_COMMIT_HOOK="conductor/pre-commit-hook.sh"

# =============================================================================
# Linter Script
# =============================================================================
# Path to linter script (used by pre-commit hook if no custom hook is set)
LINTER_SCRIPT=""
# LINTER_SCRIPT="scripts/run_all_linters.sh"

# =============================================================================
# Dev Services
# =============================================================================
# Services started by run_dev.sh. Each entry defines one process.
# Format: "name|working_dir|command|port|log_file|env_files"
#   name        — display name
#   working_dir — relative to project root
#   command     — the command to run
#   port        — port number (for status display, also exported as PORT)
#   log_file    — where to send stdout/stderr (relative to project root)
#   env_files   — colon-separated .env files to source before running
#
# The first service runs in the foreground (gets terminal). Rest run in background.
DEV_SERVICES=(
    # "backend|.|uvicorn app.main:app --reload --port 8000|8000|logs/backend.log|.env"
    # "frontend|frontend|npm run dev|5173|logs/frontend.log|"
    # "worker|services/worker|python -m worker|8001|logs/worker.log|.env:services/worker/.env"
)

# =============================================================================
# Hooks
# =============================================================================
# Optional functions called at specific points in the setup/run lifecycle.
# Override these in your project.sh to add custom behavior.

# Called after standard setup completes (env, deps, etc.)
post_setup() {
    : # no-op by default
}

# Called before starting dev services
pre_run() {
    : # no-op by default
}
