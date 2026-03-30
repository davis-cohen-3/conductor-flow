---
name: qa-browser
description: Use when verifying UI behavior in a browser — smoke tests, interaction testing, visual regression, and accessibility checks. Uses the browser automation MCP configured in .claude/mcp-servers.md.
---

# Browser QA

STARTER_CHARACTER = 🌐

When starting, announce: "🌐 Using QA-BROWSER skill — Testing in the browser"

## Pre-check

1. Read `.claude/mcp-servers.md` to see which browser automation MCP is configured (Playwright, Chrome DevTools, etc.)
2. If no browser MCP is configured: **STOP** and tell the user to set one up first
3. Get the target URL (local dev server, staging, or preview deploy)
4. Confirm the app is running and accessible

## Testing Phases

Run these phases in order. Skip phases that aren't relevant to the change.

### Phase 1: Smoke Test

Quick health check — does the app load and work at all?

- [ ] Page loads without console errors
- [ ] No failed network requests (check for 4xx/5xx)
- [ ] Core Web Vitals acceptable (LCP < 2.5s, CLS < 0.1)
- [ ] No JavaScript exceptions in console

### Phase 2: Interaction Testing

Test the actual user flows affected by the change:

- [ ] Navigation works (links, buttons, routing)
- [ ] Forms submit with valid data
- [ ] Forms show validation errors with invalid data
- [ ] Auth flows work (login, logout, protected routes)
- [ ] Critical user journeys complete end-to-end

For each interaction:
1. Describe the action taken
2. Describe the expected result
3. Describe the actual result
4. Screenshot if there's a discrepancy

### Phase 3: Visual Regression

Check layout and appearance at key breakpoints:

| Breakpoint | Width | Check |
|-----------|-------|-------|
| Mobile | 375px | Layout doesn't break, text readable |
| Tablet | 768px | Layout adapts correctly |
| Desktop | 1440px | Full layout as designed |

Look for:
- Layout shifts or overlapping elements
- Text truncation or overflow
- Missing images or icons
- Incorrect spacing or alignment

### Phase 4: Accessibility

- [ ] Keyboard navigation works (Tab through all interactive elements)
- [ ] Focus indicators visible
- [ ] Screen reader landmarks present (`<main>`, `<nav>`, `<header>`)
- [ ] All images have alt text
- [ ] Color contrast meets WCAG AA (4.5:1 for text)
- [ ] Form inputs have associated labels

If axe-core is available, run it and report violations.

## Context Window Protection

**Do not paste full page HTML or long console output into the conversation.**

Save findings to a file:

```markdown
# Browser QA Report — YYYY-MM-DD

## Target: {URL}
## Change: {what was changed}

## Smoke Test: PASS / FAIL
{details only if failed}

## Interactions: PASS / FAIL
{list of tested flows and results}

## Visual: PASS / FAIL
{layout issues found, if any}

## Accessibility: PASS / FAIL
{violations found, if any}

## Recommendation: Ship / Ship with Fixes / Block
```

Write this to `logs/qa_browser_YYYY-MM-DD.md` or the spec folder's `qa_report.md`.

## Process

### Step 1: Set Up

- Read `.claude/mcp-servers.md` for available browser MCP
- Confirm target URL is accessible
- Identify which flows to test (based on the code change)

### Step 2: Run Phases

- Phase 1 always (smoke test is fast)
- Phase 2 for any functional change
- Phase 3 for any visual/layout change
- Phase 4 for any new interactive elements

### Step 3: Report

- Write findings to file (not the conversation)
- Summarize verdict in conversation: Ship / Ship with Fixes / Block
- List blockers if any

## Checklist

Before marking complete:
- [ ] Smoke test passed (no console errors, no failed requests)
- [ ] Relevant interactions tested
- [ ] Visual check at mobile + desktop breakpoints
- [ ] Accessibility basics verified
- [ ] Findings written to file, not pasted in conversation
- [ ] Verdict communicated
