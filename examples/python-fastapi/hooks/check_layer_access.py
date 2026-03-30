#!/usr/bin/env python3
"""
Example hook: Enforce layer boundaries in a FastAPI project.

Architecture: Routes → Services → Repositories
Routes cannot import repositories directly.

Customize the layer names and import patterns for your project.
"""
import json
import re
import sys


# Configure these for your project
LAYERS = {
    'routes': {
        'path_pattern': '/routes/',
        'forbidden_imports': [r'from\s+\w+\.repositories', r'import\s+\w+\.repositories'],
        'message': 'Routes cannot import repositories directly — use services.',
    },
}


def main():
    input_data = json.load(sys.stdin)
    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    if tool_name not in ('Edit', 'Write'):
        sys.exit(0)

    file_path = tool_input.get('file_path', '')
    if not file_path.endswith('.py'):
        sys.exit(0)

    content = tool_input.get('content' if tool_name == 'Write' else 'new_string', '')
    if not content:
        sys.exit(0)

    for layer_name, config in LAYERS.items():
        if config['path_pattern'] not in file_path:
            continue

        violations = []
        for i, line in enumerate(content.split('\n'), 1):
            for pattern in config['forbidden_imports']:
                if re.search(pattern, line):
                    violations.append(f"Line {i}: {line.strip()}")

        if violations:
            msg = f"LAYER VIOLATION\n{config['message']}\n\nViolations:\n"
            for v in violations:
                msg += f"  - {v}\n"
            print(msg, file=sys.stderr)
            sys.exit(2)

    sys.exit(0)


if __name__ == '__main__':
    main()
