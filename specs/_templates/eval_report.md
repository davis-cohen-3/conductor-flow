# {FEATURE_NAME} — Eval Report

> **Date:** {DATE}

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
| 1 | ... | Met / Not met / Partial | [file:line, test name] |

## Reviewer Findings

| Reviewer | Critical | High | Medium | Low |
|----------|----------|------|--------|-----|
| Logic | 0 | 0 | 0 | 0 |
| Quality | 0 | 0 | 0 | 0 |
| Security | 0 | 0 | 0 | 0 |
| Performance | 0 | 0 | 0 | 0 |

### Critical & High Findings

- **[SEVERITY] [Reviewer]**: {description} — `file:line` — {fix}

### Medium & Low Findings

- [MEDIUM] [Reviewer] `file:line` — {description}

## Anti-Patterns & Concerns

### Anti-Patterns Found
- `file:line` — {description}

### Scalability Concerns
- {description} — {what will break and when}

### Performance Concerns
- {description} — {impact and suggested fix}

## Summary

- Hard gates: {all pass / N failures}
- Criteria: {N met / N total}
- Coverage: {N}%
- Reviewer findings: {N critical, N high, N medium, N low}
- Anti-patterns: {N found}
- Concerns: {N scalability, N performance}
- **Verdict**: Ship / Ship with caveats / Needs work

## Action Items

- [ ] [CRITICAL] {description} — `file:line` — {what to do}
- [ ] [HIGH] {description} — `file:line` — {what to do}
- [ ] [MEDIUM] {description} — `file:line` — {what to do}
