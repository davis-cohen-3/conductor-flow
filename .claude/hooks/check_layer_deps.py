#!/usr/bin/env python3
"""
PostToolUse hook: Enforce layer dependency rules.

Checks that imports in edited/written Python files respect the project's
layer architecture (e.g., routes can't import DAOs directly).

Rules are configured in .claude/layer_rules.json.
If no config exists, the hook is a no-op.

Exit codes:
- 0: No violations found (or no config)
- 2: Layer violation found, block with feedback
"""
import fnmatch
import json
import os
import re
import sys


def load_layer_rules():
    config_path = os.path.join('.claude', 'layer_rules.json')
    if not os.path.exists(config_path):
        return None
    try:
        with open(config_path) as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return None


def classify_file(file_path, rules):
    """Determine which layer a file belongs to based on its path."""
    for layer_name, layer_config in rules.get('layers', {}).items():
        for pattern in layer_config.get('paths', []):
            # Support glob-style matching
            if pattern.endswith('/'):
                if f'/{pattern}' in f'/{file_path}/' or file_path.startswith(pattern):
                    return layer_name
            elif fnmatch.fnmatch(file_path, f'**/{pattern}') or fnmatch.fnmatch(file_path, pattern):
                return layer_name
            # Also try matching just the relative portion
            for part in [file_path, os.path.basename(file_path)]:
                if fnmatch.fnmatch(part, pattern):
                    return layer_name
    return None


def extract_imports(content):
    """Extract import paths from Python code."""
    imports = []
    for line in content.splitlines():
        stripped = line.strip()
        # from x.y.z import ...
        match = re.match(r'^from\s+([\w.]+)\s+import', stripped)
        if match:
            imports.append(match.group(1))
            continue
        # import x.y.z
        match = re.match(r'^import\s+([\w.]+)', stripped)
        if match:
            imports.append(match.group(1))
    return imports


def import_matches_pattern(import_path, pattern):
    """Check if an import path matches a layer pattern.

    Pattern examples: 'core/dao/', 'connectors/', 'core/*_manager', 'api/'
    Import examples: 'src.core.dao.users_dao', 'src.connectors.stripe'
    """
    # Normalize: convert pattern slashes to dots, strip trailing slash
    norm_pattern = pattern.rstrip('/').replace('/', '.')

    # Handle glob patterns like core/*_manager
    if '*' in norm_pattern:
        # Convert to regex: core.*_manager -> core\..*_manager
        regex = norm_pattern.replace('.', r'\.').replace('*', '.*')
        if re.search(regex, import_path):
            return True
    else:
        # Direct substring match (with dot boundaries)
        if norm_pattern in import_path:
            return True
        # Also try without 'src.' prefix
        if f'src.{norm_pattern}' in import_path or import_path.startswith(norm_pattern):
            return True

    return False


def check_layer_violations(file_path, content, rules):
    violations = []

    layer = classify_file(file_path, rules)
    if not layer:
        return violations

    layer_config = rules['layers'].get(layer, {})
    forbidden_patterns = layer_config.get('cannot_import', [])

    if not forbidden_patterns:
        return violations

    imports = extract_imports(content)

    for imp in imports:
        for pattern in forbidden_patterns:
            if import_matches_pattern(imp, pattern):
                violations.append(
                    f"Layer violation: `{layer}` cannot import from `{pattern}` "
                    f"(found `{imp}`)"
                )
                break

    return violations


def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    if tool_name not in ('Edit', 'Write'):
        sys.exit(0)

    file_path = tool_input.get('file_path', '')
    if not file_path.endswith('.py'):
        sys.exit(0)

    rules = load_layer_rules()
    if not rules:
        sys.exit(0)

    if tool_name == 'Write':
        content = tool_input.get('content', '')
    else:
        content = tool_input.get('new_string', '')

    if not content:
        sys.exit(0)

    violations = check_layer_violations(file_path, content, rules)

    if violations:
        error_msg = (
            "LAYER DEPENDENCY VIOLATION\n"
            "Code imports across layer boundaries.\n\n"
            "Violations:\n"
        )
        for v in violations:
            error_msg += f"  - {v}\n"
        error_msg += (
            "\nArchitecture: routes → managers → DAOs + connectors\n"
            "See agent_docs/architecture.md for the module map.\n"
            "Rules configured in .claude/layer_rules.json."
        )
        print(error_msg, file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == '__main__':
    main()
