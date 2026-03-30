#!/usr/bin/env python3
"""
PostToolUse hook: Auto-format files and check for error-swallowing patterns.

Actions:
- Runs ruff format on Python files after Edit/Write
- Detects swallowed exceptions (bare except/pass, empty catch blocks)
- Detects fallback return values in error handlers (return {}, return [], return None)

Exit codes:
- 0: Clean (formatting applied silently if needed)
- 2: Anti-pattern violations found, block with feedback
"""
import json
import re
import subprocess
import sys


CODE_FILE_TYPES = {
    '.py', '.js', '.ts', '.tsx', '.jsx', '.go', '.java', '.rb', '.rs',
}

RUFF_FILE_TYPES = {'.py'}
JS_TS_FILE_TYPES = {'.js', '.ts', '.tsx', '.jsx'}

# MCP-related patterns where error dicts are acceptable
MCP_INDICATORS = [
    r'mcp', r'tool_result', r'is_error', r'CallToolResult',
    r'McpError', r'ToolError',
]
MCP_PATTERN = re.compile('|'.join(MCP_INDICATORS), re.IGNORECASE)


def get_file_ext(file_path):
    for ext in CODE_FILE_TYPES:
        if file_path.endswith(ext):
            return ext
    return None


def run_ruff_format(file_path):
    """Run ruff format on the file. Silently succeeds or fails."""
    try:
        subprocess.run(
            ['ruff', 'format', file_path],
            capture_output=True,
            timeout=10,
        )
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass


def run_js_ts_format(file_path):
    """Run prettier or biome on JS/TS files. Tries prettier first, then biome."""
    for cmd in [['prettier', '--write', file_path], ['biome', 'format', '--write', file_path]]:
        try:
            subprocess.run(cmd, capture_output=True, timeout=10)
            return
        except FileNotFoundError:
            continue
        except subprocess.TimeoutExpired:
            return


def has_mcp_context(content):
    """Check if the content has MCP-related context where error dicts are OK."""
    return bool(MCP_PATTERN.search(content))


def check_python_error_patterns(content):
    violations = []
    lines = content.splitlines()
    mcp_context = has_mcp_context(content)

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()

        # bare except: pass
        if re.match(r'^except(\s+\w+)?(\s+as\s+\w+)?:\s*$', stripped):
            # Look ahead for pass or empty body
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                if next_line == 'pass' or next_line == '...':
                    violations.append(
                        f"Line {i + 1}: Swallowed exception — except block "
                        f"with only `{next_line}`. Handle or re-raise the error."
                    )

            # Look ahead for fallback returns
            for j in range(i + 1, min(i + 5, len(lines))):
                next_stripped = lines[j].strip()
                if not next_stripped or next_stripped.startswith('#'):
                    continue
                if _is_fallback_return(next_stripped) and not mcp_context:
                    violations.append(
                        f"Line {j + 1}: Fallback return value in except block — "
                        f"`{next_stripped}` masks the real error. Re-raise or propagate."
                    )
                    break
                if next_stripped and not next_stripped.startswith('#'):
                    break

        i += 1

    return violations


def check_js_error_patterns(content):
    violations = []
    lines = content.splitlines()
    mcp_context = has_mcp_context(content)

    i = 0
    while i < len(lines):
        stripped = lines[i].strip()

        # catch blocks
        if re.match(r'^}\s*catch\s*\(', stripped) or re.match(r'^catch\s*\(', stripped):
            # Look ahead for empty body or fallback returns
            brace_depth = stripped.count('{') - stripped.count('}')
            for j in range(i + 1, min(i + 8, len(lines))):
                body_line = lines[j].strip()
                brace_depth += body_line.count('{') - body_line.count('}')

                if body_line == '}' and brace_depth <= 0:
                    # Empty or near-empty catch
                    inner = ''.join(
                        l.strip() for l in lines[i + 1:j]
                        if l.strip() and not l.strip().startswith('//')
                    )
                    if not inner:
                        violations.append(
                            f"Line {i + 1}: Empty catch block — swallows the error silently."
                        )
                    break

                if _is_fallback_return(body_line) and not mcp_context:
                    violations.append(
                        f"Line {j + 1}: Fallback return value in catch block — "
                        f"`{body_line}` masks the real error. Re-throw or propagate."
                    )
                    break

                if brace_depth <= 0:
                    break

        i += 1

    return violations


def _is_fallback_return(line):
    """Check if a line is a fallback return with empty dict/list/null."""
    return bool(re.match(
        r'^return\s+('
        r'\{\}|'           # return {}
        r'\[\]|'           # return []
        r'None|'           # return None
        r'null|'           # return null
        r'undefined|'      # return undefined
        r'\{\s*\}|'        # return { }
        r'\[\s*\]'         # return [ ]
        r')\s*;?\s*$',
        line
    ))


def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    if tool_name not in ('Edit', 'Write'):
        sys.exit(0)

    file_path = tool_input.get('file_path', '')
    ext = get_file_ext(file_path)

    if not ext:
        sys.exit(0)

    # Run formatter based on file type
    if ext in RUFF_FILE_TYPES:
        run_ruff_format(file_path)
    elif ext in JS_TS_FILE_TYPES:
        run_js_ts_format(file_path)

    # Check for error-swallowing patterns in the written content
    if tool_name == 'Write':
        content = tool_input.get('content', '')
    else:
        content = tool_input.get('new_string', '')

    if not content:
        sys.exit(0)

    violations = []

    if ext == '.py':
        violations = check_python_error_patterns(content)
    elif ext in ('.js', '.ts', '.tsx', '.jsx'):
        violations = check_js_error_patterns(content)

    if violations:
        error_msg = (
            "ERROR HANDLING VIOLATION\n"
            "Code swallows errors or returns fallback values that mask failures.\n\n"
            "Violations:\n"
        )
        for v in violations:
            error_msg += f"  - {v}\n"
        error_msg += (
            "\nFix: Handle errors explicitly — log + re-raise, propagate, or "
            "return a meaningful error type.\n"
            "Note: Error dicts are acceptable when required by protocol "
            "(e.g., MCP tool responses)."
        )
        print(error_msg, file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == '__main__':
    main()
