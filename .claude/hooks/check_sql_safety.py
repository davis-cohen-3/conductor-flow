#!/usr/bin/env python3
"""
PostToolUse hook: Detect unsafe SQL patterns across languages.

Detects:
- Python: f-strings, .format(), concatenation with SQL keywords
- JavaScript/TypeScript: template literals with SQL keywords
- General: string concatenation with SQL keywords

Exit codes:
- 0: No violations found
- 2: Violations found, block with feedback
"""
import json
import re
import sys

SQL_KEYWORDS = [
    'SELECT', 'INSERT', 'UPDATE', 'DELETE', 'FROM', 'WHERE',
    'JOIN', 'CREATE', 'DROP', 'ALTER', 'TRUNCATE', 'INTO',
    'VALUES', 'SET', 'ORDER BY', 'GROUP BY', 'HAVING', 'LIMIT',
]

SQL_PATTERN = re.compile(
    r'\b(' + '|'.join(SQL_KEYWORDS) + r')\b',
    re.IGNORECASE
)

SQL_FILE_TYPES = {
    '.py', '.js', '.ts', '.tsx', '.jsx', '.go', '.java', '.rb', '.rs',
}


def is_relevant_file(file_path):
    for ext in SQL_FILE_TYPES:
        if file_path.endswith(ext):
            return True
    return False


def check_python_sql(content):
    violations = []
    lines = content.splitlines()

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('#'):
            continue
        if re.search(r'f["\'].*\{.*\}.*["\']', stripped) and SQL_PATTERN.search(stripped):
            if '# noqa' not in stripped:
                violations.append(
                    f"Line {i}: f-string with SQL — use parameterized query instead"
                )
        if '.format(' in stripped and SQL_PATTERN.search(stripped):
            if '# noqa' not in stripped:
                violations.append(
                    f"Line {i}: .format() with SQL — use parameterized query instead"
                )

    return violations


def check_js_sql(content):
    violations = []
    lines = content.splitlines()

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if stripped.startswith('//') or stripped.startswith('*'):
            continue
        if re.search(r'`[^`]*\$\{[^}]+\}[^`]*`', stripped) and SQL_PATTERN.search(stripped):
            if '// noqa' not in stripped:
                violations.append(
                    f"Line {i}: template literal with SQL — use parameterized query instead"
                )
        if ('+' in stripped and
            ('"' in stripped or "'" in stripped) and
            SQL_PATTERN.search(stripped)):
            if '// noqa' not in stripped:
                violations.append(
                    f"Line {i}: string concatenation with SQL — use parameterized query instead"
                )

    return violations


def check_general_sql(content, file_path):
    violations = []
    lines = content.splitlines()

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if '+' in stripped and SQL_PATTERN.search(stripped):
            quote_count = stripped.count('"') + stripped.count("'")
            if quote_count >= 2:
                violations.append(
                    f"Line {i}: possible SQL string concatenation — use parameterized query"
                )

    return violations


def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    if tool_name not in ('Edit', 'Write'):
        sys.exit(0)

    file_path = tool_input.get('file_path', '')

    if not is_relevant_file(file_path):
        sys.exit(0)

    if tool_name == 'Write':
        content = tool_input.get('content', '')
    else:
        content = tool_input.get('new_string', '')

    if not content:
        sys.exit(0)

    violations = []

    if file_path.endswith('.py'):
        violations = check_python_sql(content)
    elif file_path.endswith(('.js', '.ts', '.tsx', '.jsx')):
        violations = check_js_sql(content)
    else:
        violations = check_general_sql(content, file_path)

    if violations:
        error_msg = (
            "SQL SAFETY VIOLATION\n"
            "Code contains potential SQL injection risks.\n\n"
            "Violations found:\n"
        )
        for v in violations:
            error_msg += f"  - {v}\n"
        error_msg += (
            "\nFix: Use parameterized queries instead of string interpolation.\n"
            "Examples:\n"
            "  Python:     cursor.execute('SELECT * FROM t WHERE id = $1', (id,))\n"
            "  JS/TS:      db.query('SELECT * FROM t WHERE id = $1', [id])\n"
            "  Go:         db.Query('SELECT * FROM t WHERE id = $1', id)"
        )
        print(error_msg, file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == '__main__':
    main()
