#!/usr/bin/env python3
"""
PreToolUse hook: Block writes to protected files.

Protected paths are configured in .claude/protected_files.json:
{
  "protected": [
    ".env",
    ".env.*",
    "*.key",
    "*.pem",
    "package-lock.json",
    "poetry.lock"
  ]
}

Supports exact names and glob patterns (*, **).
If no config file exists, uses sensible defaults.

Exit codes:
- 0: File is not protected, proceed
- 2: File is protected, block the write
"""
import fnmatch
import json
import os
import sys

DEFAULT_PROTECTED = [
    '.env',
    '.env.*',
    '*.key',
    '*.pem',
    '*.cert',
    '*.p12',
    'credentials.json',
    'secrets.yaml',
    'secrets.yml',
]


def load_protected_patterns():
    """Load protected file patterns from config, falling back to defaults."""
    config_path = os.path.join('.claude', 'protected_files.json')

    if os.path.exists(config_path):
        try:
            with open(config_path) as f:
                config = json.load(f)
            return config.get('protected', DEFAULT_PROTECTED)
        except (json.JSONDecodeError, IOError):
            return DEFAULT_PROTECTED

    return DEFAULT_PROTECTED


def is_protected(file_path, patterns):
    """Check if a file path matches any protected pattern."""
    basename = os.path.basename(file_path)
    rel_path = file_path

    for pattern in patterns:
        # Match against basename (e.g., ".env", "*.key")
        if fnmatch.fnmatch(basename, pattern):
            return pattern
        # Match against full relative path (e.g., "config/**/*.secret")
        if fnmatch.fnmatch(rel_path, pattern):
            return pattern

    return None


def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    if tool_name not in ('Edit', 'Write'):
        sys.exit(0)

    file_path = tool_input.get('file_path', '')
    if not file_path:
        sys.exit(0)

    patterns = load_protected_patterns()
    matched_pattern = is_protected(file_path, patterns)

    if matched_pattern:
        error_msg = (
            f"FILE PROTECTION VIOLATION\n"
            f"Blocked write to protected file: {file_path}\n"
            f"Matched pattern: {matched_pattern}\n\n"
            f"Protected files are configured in .claude/protected_files.json.\n"
            f"If this write is intentional, ask the user to update the protection list."
        )
        print(error_msg, file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == '__main__':
    main()
