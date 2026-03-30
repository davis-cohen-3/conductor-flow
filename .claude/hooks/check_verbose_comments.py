#!/usr/bin/env python3
"""
PostToolUse hook: Block verbose/decorative comment patterns.

Supports multiple languages by detecting comment syntax from file extension.

Catches:
- Section dividers (===, ---, ***)
- "This function/method/class..." comments
- "The following code..." comments
- Obvious inline comments ("return result", "loop through")

Exit codes:
- 0: No violations found
- 2: Violations found, block with feedback
"""
import json
import re
import sys

COMMENT_PREFIXES = {
    '.py': [r'#'],
    '.rb': [r'#'],
    '.sh': [r'#'],
    '.yml': [r'#'],
    '.yaml': [r'#'],
    '.js': [r'//', r'/\*'],
    '.ts': [r'//', r'/\*'],
    '.tsx': [r'//', r'/\*'],
    '.jsx': [r'//', r'/\*'],
    '.go': [r'//', r'/\*'],
    '.java': [r'//', r'/\*'],
    '.rs': [r'//', r'/\*'],
    '.c': [r'//', r'/\*'],
    '.cpp': [r'//', r'/\*'],
    '.cs': [r'//', r'/\*'],
    '.swift': [r'//', r'/\*'],
    '.kt': [r'//', r'/\*'],
}

VERBOSE_PATTERNS = [
    (r'^[=\-*#/]{4,}\s*$', "Section divider line (decorative)"),
    (r'^[=\-*#/]{2,}.*[=\-*#/]{2,}\s*$', "Decorated section header"),
    (r'This\s+(function|method|class|module|variable|code|block|section)\s',
     "Comment starting with 'This function/method...'"),
    (r'The\s+following\s+(code|function|method|block|section)\s',
     "Comment starting with 'The following...'"),
    (r'(Below|Above)\s+(we|is|are)\s', "Comment using 'Below/Above we...'"),
    (r'(Return|Returns)\s+(the\s+)?(result|value|data)\.?\s*$',
     "Obvious comment about returning"),
    (r'(Loop|Iterate)\s+(through|over)\s+(the\s+)?(items|elements|list|array)',
     "Obvious comment about looping"),
    (r'(Check|Verify)\s+(if|whether)\s+(the\s+)?(condition|value)',
     "Obvious comment about checking"),
    (r'Initialize\s+(the\s+)?(variable|value|counter|list|dict|map|array)',
     "Obvious comment about initialization"),
    (r'Set\s+\w+\s+to\s+', "Obvious comment 'Set X to Y'"),
    (r'Increment\s+(the\s+)?(counter|value|index)',
     "Obvious comment about incrementing"),
    (r'Add\s+(the\s+)?\w+\s+to\s+(the\s+)?(list|array|dict|map|set)',
     "Obvious comment about adding to collection"),
    (r'Create\s+(a\s+)?(new\s+)?(instance|object)\s+of\s+',
     "Obvious comment about creating instance"),
    (r'Call\s+(the\s+)?\w+\s+(method|function)',
     "Obvious comment about calling function"),
    (r'(Import|Importing)\s+(the\s+)?(necessary|required)\s+',
     "Obvious comment about imports"),
    (r'(Define|Defining)\s+(a\s+)?(helper\s+)?(function|method|class)\s+',
     "Obvious comment about defining something"),
]


def get_comment_prefixes(file_path):
    for ext, prefixes in COMMENT_PREFIXES.items():
        if file_path.endswith(ext):
            return prefixes
    return None


def extract_comment_content(line, prefixes):
    stripped = line.strip()
    for prefix in prefixes:
        match = re.match(prefix + r'\s*(.*)', stripped)
        if match:
            return match.group(1) if match.lastindex else ''
    return None


def check_verbose_comments(content, file_path):
    prefixes = get_comment_prefixes(file_path)
    if not prefixes:
        return []

    violations = []
    lines = content.splitlines()

    for i, line in enumerate(lines, 1):
        stripped = line.strip()
        if not stripped:
            continue

        if stripped.startswith('#!') or stripped.startswith('//!'):
            continue

        comment_content = extract_comment_content(line, prefixes)
        if comment_content is None:
            continue

        for pattern, description in VERBOSE_PATTERNS:
            if re.search(pattern, comment_content, re.IGNORECASE):
                violations.append(f"Line {i}: {description}")
                break

    return violations


def main():
    input_data = json.load(sys.stdin)

    tool_name = input_data.get('tool_name', '')
    tool_input = input_data.get('tool_input', {})

    if tool_name not in ('Edit', 'Write'):
        sys.exit(0)

    file_path = tool_input.get('file_path', '')

    if not get_comment_prefixes(file_path):
        sys.exit(0)

    if tool_name == 'Write':
        content = tool_input.get('content', '')
    else:
        content = tool_input.get('new_string', '')

    if not content:
        sys.exit(0)

    violations = check_verbose_comments(content, file_path)

    if violations:
        error_msg = (
            "VERBOSE COMMENT VIOLATION\n"
            "Comments should be minimal and meaningful.\n\n"
            "Violations:\n"
        )
        for v in violations:
            error_msg += f"  - {v}\n"
        error_msg += (
            "\nFix: Remove decorative/obvious comments. "
            "Code should be self-documenting."
        )
        print(error_msg, file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == '__main__':
    main()
