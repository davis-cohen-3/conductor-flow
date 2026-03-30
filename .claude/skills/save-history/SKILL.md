---
name: save-history
description: Use at ~60% context usage, before starting a new chat, or after completing significant work. Saves session summary and extracts learnings so future sessions can pick up where this one left off.
---

# Save Session History

STARTER_CHARACTER = 💾

When starting, announce: "💾 Using SAVE-HISTORY skill — Preserving session state"

## Workflow

### Step 1: Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

### Step 2: Determine Session Number

```bash
ls ${SPEC_DIR}/sessions/ 2>/dev/null | tail -1
```

Next session = highest number + 1 (start at 001)

### Step 2b: Check Active Session Log

Check if `${SPEC_DIR}/sessions/active.md` exists. If so, read it — these are decisions logged during the session by skills (TDD, spec-driven-dev). Incorporate them into the Key Decisions and What Did NOT Work sections of the session file. After the session file is written, delete `active.md`.

### Step 3: Create Session File

Create `${SPEC_DIR}/sessions/{NNN}_{summary}.md`:

- `{NNN}` = session number (001, 002, 003...)
- `{summary}` = 3-5 word description (lowercase, hyphens)

```markdown
# Session: {Brief Summary}

**Date:** YYYY-MM-DD
**Branch:** {branch-name}

## Summary

[2-3 sentences: what was accomplished this session]

## Key Decisions

- Decision 1: Why we chose X over Y
- Decision 2: Approach for handling Z

## Code Changes

- Created: `path/to/new_file`
- Modified: `path/to/changed_file`
- Deleted: `path/to/removed_file`

## What Did NOT Work

- [Approach that was tried and failed, and why it failed]
- [Dead end that should not be re-attempted without new information]

This is the most critical section. Future sessions will re-try failed approaches if they aren't documented here.

## Open Questions

- Unresolved question for next session

## Next Steps

- [ ] Task still pending
- [ ] Follow-up work needed
```

### Step 4: Extract Learnings

Review the session for learnings and save to `learnings/raw/{date}_{issue}.md`:

```markdown
# Learnings: {issue} — {date}

## What Worked
- [Approach or technique that was effective]

## Mistakes Caught
- [Error made and how it was caught/fixed]

## New Conventions
- [Any new pattern or convention that emerged]

## Pain Points
- [Friction encountered during the session]
```

Only create the learnings file if there are genuine learnings to capture. Skip if the session was routine.

### Step 5: Confirm

Announce:
- Session saved to: `${SPEC_DIR}/sessions/{NNN}_{summary}.md`
- Learnings saved to: `learnings/raw/{date}_{issue}.md` (if applicable)
- Suggest: "Start a new session and hand off the relevant spec docs to resume context."

## What to Include

- High-level summary of work done
- Key architectural decisions and rationale
- File paths changed (not code snippets)
- Open questions and blockers
- Next steps for continuation
- Learnings (what worked, mistakes, new conventions)

## What NOT to Include

- Full code snippets
- Verbose debugging logs
- Back-and-forth conversation details
- Intermediate failed attempt details (but DO document the high-level approach and why it failed)
