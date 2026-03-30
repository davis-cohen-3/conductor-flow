# Conductor Scripts

Workspace setup, run, and teardown utilities for Conductor by Melty Labs.

## Files

| File | Purpose |
|------|---------|
| `conductor.json` | Tells Conductor which scripts to run for setup/run/archive |
| `project.sh` | **Your config** — env files, Python venvs, Node projects, dev services |
| `setup_workspace.sh` | One-time workspace initialization (framework + project deps) |
| `run_dev.sh` | Start dev services defined in project.sh |
| `archive_workspace.sh` | Clean up on workspace archive |

## Quick Start

1. Edit `conductor/project.sh` with your project's configuration
2. Run setup: `./conductor/setup_workspace.sh`
3. Run dev: `./conductor/run_dev.sh`

## project.sh Configuration

This is the only file you need to edit. It defines:

**Environment files** — managed via symlink (shared secrets) or copy-from-example:
```bash
ENV_FILES=(".env.example:.env")
ENV_LOCAL_OVERRIDES=("s/DB_NAME=prod_db/DB_NAME=dev_db/")
```

**Python environments** — auto-creates venvs and installs dependencies:
```bash
PYTHON_ENVS=(".:requirements.txt" "services/worker:pyproject.toml")
```

**Node.js projects** — runs npm install:
```bash
NODE_PROJECTS=("frontend")
```

**Dev services** — started by run_dev.sh:
```bash
DEV_SERVICES=(
    "backend|.|uvicorn app:app --reload --port 8000|8000|logs/backend.log|.env"
    "frontend|frontend|npm run dev|5173|logs/frontend.log|"
)
```

**Lifecycle hooks** — custom bash functions:
```bash
post_setup() { echo "Run DB migrations..."; }
pre_run() { echo "Check prerequisites..."; }
```

## How It Works

### Setup (setup_workspace.sh)

**Phase 1 — Framework:** Creates specs/, learnings/, plans/, agent_docs/, CLAUDE.md, .gitignore entries.

**Phase 2 — Project:** Sources `project.sh` and handles env files (symlink from `CONDUCTOR_ROOT_PATH` or copy from example), Python venvs (uv or pip), Node deps, pre-commit hooks, and your `post_setup()` hook.

### Run (run_dev.sh)

Sources `project.sh`, calls your `pre_run()` hook, then starts each service in `DEV_SERVICES`. Background services log to their configured files. The last service runs in the foreground (gets the terminal).

Options:
- `--bg-all` — run all services in background (used by conductor.json)
- `--service NAME` — run only the named service

### Archive (archive_workspace.sh)

Removes logs/, plans/, sessions, build artifacts, and venvs. Preserves learnings and specs.

## Manual Usage

```bash
./conductor/setup_workspace.sh    # One-time setup
./conductor/run_dev.sh            # Start all services
./conductor/run_dev.sh --service backend   # Start one service
./conductor/archive_workspace.sh  # Clean up
```
