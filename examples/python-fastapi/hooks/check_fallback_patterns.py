#!/usr/bin/env python3
"""
Example hook: Block error-masking anti-patterns in Python.

Detects:
- dict.get(key, default) with non-None defaults (should use dict[key])
- except: pass (should raise or handle meaningfully)
- isinstance/hasattr with fallback else (masks type errors)

Customize FILE_EXCLUSIONS for your project.
"""
import ast
import json
import sys


FILE_EXCLUSIONS = {
    "isinstance_hasattr": [],
    "dict_get": [],
}


def is_excluded(file_path, rule):
    for excluded in FILE_EXCLUSIONS.get(rule, []):
        if file_path.endswith(excluded):
            return True
    return False


class FallbackVisitor(ast.NodeVisitor):
    def __init__(self, file_path, source_lines):
        self.file_path = file_path
        self.source_lines = source_lines
        self.violations = []

    def _has_noqa(self, lineno):
        if lineno < 1 or lineno > len(self.source_lines):
            return False
        return "# noqa" in self.source_lines[lineno - 1]

    def visit_Call(self, node):
        if not is_excluded(self.file_path, "dict_get"):
            if isinstance(node.func, ast.Attribute) and node.func.attr == 'get':
                if len(node.args) >= 2:
                    default_arg = node.args[1]
                    if not (isinstance(default_arg, ast.Constant) and default_arg.value is None):
                        if not self._has_noqa(node.lineno):
                            self.violations.append(
                                f"Line {node.lineno}: dict.get() with default — use dict[key] to fail fast"
                            )
        self.generic_visit(node)

    def visit_ExceptHandler(self, node):
        is_swallowed = (
            len(node.body) == 1 and isinstance(node.body[0], ast.Pass)
        )
        if is_swallowed and not self._has_noqa(node.lineno):
            exc_type = "Exception" if node.type is None else ast.unparse(node.type)
            self.violations.append(
                f"Line {node.lineno}: Swallowed exception (except {exc_type}: pass)"
            )
        self.generic_visit(node)

    def visit_If(self, node):
        if not is_excluded(self.file_path, "isinstance_hasattr"):
            if isinstance(node.test, ast.Call) and isinstance(node.test.func, ast.Name):
                if node.test.func.id in ('isinstance', 'hasattr') and node.orelse:
                    else_is_raise = len(node.orelse) == 1 and isinstance(node.orelse[0], ast.Raise)
                    if not else_is_raise and not self._has_noqa(node.lineno):
                        self.violations.append(
                            f"Line {node.lineno}: {node.test.func.id}() with fallback else"
                        )
        self.generic_visit(node)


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

    try:
        source_lines = content.splitlines()
        tree = ast.parse(content)
    except SyntaxError:
        sys.exit(0)

    visitor = FallbackVisitor(file_path, source_lines)
    visitor.visit(tree)

    if visitor.violations:
        msg = "FALLBACK PATTERN VIOLATION\nCode contains error-masking patterns.\n\nViolations:\n"
        for v in visitor.violations:
            msg += f"  - {v}\n"
        msg += "\nFix: Use fail-fast patterns. See agent_docs/code-quality.md."
        print(msg, file=sys.stderr)
        sys.exit(2)

    sys.exit(0)


if __name__ == '__main__':
    main()
