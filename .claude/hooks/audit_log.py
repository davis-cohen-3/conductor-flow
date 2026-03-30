#!/usr/bin/env python3
"""
PostToolUse hook (async): Append tool usage to an audit log.

Logs tool name, file path (if applicable), and timestamp to
.claude/audit.log in JSONL format.

Runs async so it never blocks Claude's flow.

Exit codes:
- 0: Always (logging should never block)
"""
import json
import os
import sys
from datetime import datetime, timezone


def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    entry = {
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'tool': tool_name,
    }

    # Capture relevant context per tool type
    file_path = tool_input.get('file_path', '')
    if file_path:
        entry['file'] = file_path

    command = tool_input.get('command', '')
    if command:
        entry['command'] = command[:200]  # Truncate long commands

    pattern = tool_input.get('pattern', '')
    if pattern:
        entry['pattern'] = pattern

    log_path = os.path.join('.claude', 'audit.log')

    try:
        os.makedirs(os.path.dirname(log_path), exist_ok=True)
        with open(log_path, 'a') as f:
            f.write(json.dumps(entry) + '\n')
    except IOError:
        pass

    sys.exit(0)


if __name__ == '__main__':
    main()
