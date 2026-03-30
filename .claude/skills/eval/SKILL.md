---
name: eval
description: Use after implementation is complete to evaluate the work. Runs hard gates (tests, linter, coverage), verifies all requirements are met, dispatches reviewer agents, and flags anti-patterns, scalability, and performance concerns. Evaluates and reports — does not fix.
---

# Eval

STARTER_CHARACTER = ✅

When starting, announce: "✅ Using EVAL skill — Evaluating implementation"

**Eval evaluates and reports. It does NOT fix issues.** The report must be detailed enough that a fresh agent can fix every finding without re-investigating.

## Dependency Check

### Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

Before anything else:
- Check for `requirements.md` in `${SPEC_DIR}`
- Verify it contains an **Acceptance Criteria** section with at least one criterion
- If missing: **STOP** and tell the user: "No requirements.md with acceptance criteria found."

## Context Window Protection

**Do not paste verbose test output, linter output, or reviewer findings into the conversation.**

All detailed output goes into `${SPEC_DIR}/eval_report.md`. Only show the summary table and verdict in conversation.

## Process

### Step 1: Hard Gates — Tests, Linter, Coverage

Run these first. If they fail, nothing else matters.

**1a. Test Suite**
```bash
# Run full test suite (use project's test command from CLAUDE.md or agent_docs)
pytest --tb=short -q
```
Record: total, passed, failed, skipped.

**Gate: All tests must pass.** If any fail, record failures and skip to report — no point reviewing code that doesn't work.

**1b. Linter**
```bash
# Run project's linter
ruff check .
```
Record: violation count, file:line for each.

**Gate: Linter must be clean.** If violations exist, record them.

**1c. Type Checker** (if applicable)
```bash
# Run type checker
mypy src/
```
Record: error count, file:line for each.

**1d. Test Coverage**
```bash
# Run with coverage
pytest --cov=src --cov-report=term-missing -q
```
Record: overall coverage percentage, files with low coverage (<70%).

Flag any files changed in this feature that have coverage below 70%.

### Step 2: Requirements Verification

For EACH acceptance criterion from `requirements.md`:

1. **Find the implementation** — locate the specific code that satisfies this criterion
2. **Find the test** — locate the test that verifies this criterion
3. **Verify** — run the test or trace the logic
4. **Record evidence** — file:line and test name
5. **Mark status**:
   - **Met** — criterion fully satisfied with evidence
   - **Not met** — describe what's missing and where it should go
   - **Partial** — describe the gap

### Step 3: Dispatch Reviewer Agents

Launch all 4 reviewer agents in parallel using the Agent tool. Save their output — do not paste it into conversation.

1. **reviewer-logic** — implementation matches spec, no missing edge cases
2. **reviewer-quality** — DRY, naming, test quality, readability, dead code
3. **reviewer-security** — OWASP top 10, input validation, auth, data exposure
4. **reviewer-perf** — N+1 queries, blocking I/O, resource leaks, missing indexes

Collect findings from each. Categorize by severity: Critical / High / Medium / Low.

### Step 4: Anti-Pattern & Codebase Health Scan

Look beyond the reviewer findings for broader concerns:

**Anti-patterns:**
- Swallowed exceptions or bare `except: pass`
- Fallback return values hiding errors (`return {}`, `return None`)
- Business logic in the wrong layer (routes doing service work, DAOs doing business logic)
- Hardcoded values that should be config
- Copy-pasted code that should be extracted

**Scalability concerns:**
- Queries that will degrade with data growth (missing LIMIT, full table scans)
- Operations that should be async/background but are synchronous
- Missing pagination on list endpoints
- Unbounded loops or recursive calls

**Performance concerns:**
- N+1 query patterns
- Missing database indexes for new query patterns
- Large data loaded into memory unnecessarily
- Missing caching where data is read-heavy and rarely changes

### Step 5: Generate Eval Report

Write `${SPEC_DIR}/eval_report.md`:

```markdown
# Eval Report: {feature name}
Date: {date}

## Hard Gates

| Gate | Status | Details |
|------|--------|---------|
| Tests | PASS/FAIL | N passed, N failed, N skipped |
| Linter | PASS/FAIL | N violations |
| Type checker | PASS/FAIL | N errors |
| Coverage | {N}% | Files below 70%: [list] |

## Requirements Verification

| # | Criterion | Status | Evidence |
|---|-----------|--------|----------|
| 1 | [text] | Met/Not met/Partial | [file:line, test name] |

For NOT MET or PARTIAL criteria:
- **What's missing**: [specific description]
- **Where it should go**: [file path, function/class name]
- **Related code**: [file:line of nearest relevant implementation]

## Reviewer Findings

| Reviewer | Critical | High | Medium | Low |
|----------|----------|------|--------|-----|
| Logic | 0 | 0 | 0 | 0 |
| Quality | 0 | 0 | 0 | 0 |
| Security | 0 | 0 | 0 | 0 |
| Performance | 0 | 0 | 0 | 0 |

### Critical & High Findings

For each:
- **[SEVERITY] [Reviewer]**: [description]
- **File**: [file:line]
- **What's wrong**: [specific problem]
- **Fix**: [what to do]

### Medium & Low Findings

- [MEDIUM] [Reviewer] [file:line] — [description]

## Anti-Patterns & Concerns

### Anti-Patterns Found
- [file:line] — [description]

### Scalability Concerns
- [description] — [what will break and when]

### Performance Concerns
- [description] — [impact and suggested fix]

## Summary

- Hard gates: {all pass / N failures}
- Criteria: {N met / N total}
- Coverage: {N}%
- Reviewer findings: {N critical, N high, N medium, N low}
- Anti-patterns: {N found}
- Concerns: {N scalability, N performance}
- **Verdict**: Ship / Ship with caveats / Needs work

## Action Items

Ordered by priority. Each item is self-contained — a fresh agent can fix it from this description alone.

- [ ] [CRITICAL] [description] — [file:line] — [what to do]
- [ ] [HIGH] [description] — [file:line] — [what to do]
- [ ] [MEDIUM] [description] — [file:line] — [what to do]
```

### Step 6: Present Verdict

In the conversation, show only:

1. The hard gates table (pass/fail)
2. Requirements: N met / N total
3. Reviewer findings summary (counts only)
4. Anti-patterns and concerns count
5. **Verdict**: Ship / Ship with caveats / Needs work
6. Link to full report: `${SPEC_DIR}/eval_report.md`

## Verdict Criteria

- **Ship** — all gates pass, all criteria met, no critical/high findings, no anti-patterns
- **Ship with caveats** — all gates pass, all criteria met, only medium/low findings or minor concerns
- **Needs work** — any gate fails, any criterion not met, or any critical/high finding
