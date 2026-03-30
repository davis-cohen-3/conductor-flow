---
name: dev-script
description: Use when writing bash scripts, Python utility scripts, or dev tooling (setup scripts, CI helpers, data scripts, automation). Covers safety patterns, uv for Python deps, and executable conventions.
---

# Dev Scripts & Tooling

STARTER_CHARACTER = 🔧

When starting, announce: "🔧 Using DEV-SCRIPT skill — Writing dev tooling"

## Pre-check

1. Check existing scripts in the project (`scripts/`, `bin/`, `tools/`, project root) to match conventions
2. Determine if this is a **bash script** or **Python script** based on complexity:
   - Bash: file operations, git automation, CI glue, simple orchestration
   - Python: anything with data processing, API calls, complex logic, or dependencies beyond coreutils

## Bash Scripts

### Safety First

Every bash script starts with:

```bash
#!/usr/bin/env bash
set -euo pipefail
```

- `set -e` — exit on any error
- `set -u` — error on undefined variables
- `set -o pipefail` — catch errors in piped commands

### Conventions

- **Keep scripts minimal.** No excessive comments, no decorative output, no unnecessary echo statements.
- **Input validation is straightforward.** Check required args exist, print usage to stderr if missing:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ $# -lt 1 ]]; then
    echo "Usage: $0 <environment>" >&2
    exit 1
fi

ENVIRONMENT="$1"
```

- **Don't preemptively check** for command availability when errors would be apparent during execution
- **Quote all variables**: `"$VAR"` not `$VAR`
- **Use `[[ ]]`** for conditionals, not `[ ]`
- **Use functions** for anything called more than once or that benefits from a name
- **Make scripts executable**: `chmod +x script.sh`

### Common Patterns

```bash
# Temp file cleanup
TMPFILE=$(mktemp)
trap 'rm -f "$TMPFILE"' EXIT

# Directory-relative paths (script works from anywhere)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Default values
TIMEOUT="${TIMEOUT:-30}"

# Confirm before destructive action
read -rp "This will delete all logs. Continue? [y/N] " confirm
[[ "$confirm" == [yY] ]] || exit 0
```

## Python Scripts

### Standalone Scripts (uv)

For single-file Python scripts with dependencies, use uv inline metadata (PEP 723):

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["requests", "rich"]
# ///

"""One-line description of what this script does."""

import requests
from rich import print

def main():
    # script logic here
    pass

if __name__ == "__main__":
    main()
```

Run with: `uv run script.py` — uv handles the virtual environment and dependencies automatically.

### When to Use uv Scripts vs. Project Code

| Use uv script when | Use project module when |
|---------------------|------------------------|
| One-off automation | Part of the application |
| CI/CD helpers | Shared across modules |
| Data migration scripts | Needs project's models/config |
| Dev setup tools | Will be imported by other code |

### Python Script Conventions

- Always have a `main()` function and `if __name__ == "__main__"` guard
- Use `argparse` for anything with more than 1-2 arguments
- Print errors to stderr: `print("Error: ...", file=sys.stderr)`
- Exit with appropriate codes: `sys.exit(1)` for errors
- No global mutable state — pass data through function arguments

### Common Patterns

```python
# Argument parsing
import argparse

def main():
    parser = argparse.ArgumentParser(description="Process data files")
    parser.add_argument("input", help="Input file path")
    parser.add_argument("--dry-run", action="store_true", help="Show what would be done")
    args = parser.parse_args()

    process(args.input, dry_run=args.dry_run)

# Progress for long operations
from rich.progress import track

for item in track(items, description="Processing..."):
    process(item)
```

## Process

### Step 1: Define the Script

- What does it do? (one sentence)
- Who runs it? (dev, CI, cron)
- What inputs does it need?
- What side effects does it have?

### Step 2: Choose Bash or Python

- Bash for simple orchestration, file ops, git automation
- Python for anything with logic, deps, or data processing

### Step 3: Write It

1. Start with the shebang and safety/metadata
2. Add input validation
3. Write the core logic
4. Test manually — scripts rarely need automated tests unless they're complex

## Checklist

Before marking complete:
- [ ] Shebang line present (`#!/usr/bin/env bash` or `#!/usr/bin/env -S uv run --script`)
- [ ] Bash: `set -euo pipefail` present
- [ ] Python: uv metadata block with dependencies (if standalone)
- [ ] Input validation with usage message
- [ ] Script is executable (`chmod +x`)
- [ ] Tested manually
- [ ] Matches existing scripts in project style
