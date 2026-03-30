---
name: learnings
description: Use when the user asks to review learnings, or when there are 5+ raw learning files that haven't been analyzed. Finds recurring patterns and promotes them to permanent conventions.
---

# Learnings

STARTER_CHARACTER = 💡

When starting, announce: "💡 Using LEARNINGS skill — Analyzing raw learnings for patterns"

## Process

### Step 1: Read Raw Learnings

1. Read all files in `learnings/raw/`
2. If the directory is empty: announce "No raw learnings found yet. Use `/save-history` after sessions to capture learnings." and stop.
3. Parse each file for:
   - What worked well
   - Mistakes caught
   - New conventions discovered
   - Pain points encountered
   - Workarounds applied

### Step 2: Read Existing Patterns

1. Read all files in `learnings/patterns/` (if any exist)
2. Note what's already been promoted to avoid duplicates

### Step 3: Identify Recurring Themes

Look for themes that appear in 3+ raw learnings:
- Same type of mistake repeated
- Same workaround applied multiple times
- Same convention emerging organically
- Same pain point encountered across different features

**Recency matters.** Learnings from the last 30 days carry full weight. Older learnings are still evidence, but if a pattern only appears in old files and hasn't recurred recently, it may no longer be relevant — flag it as "stale pattern" and let the user decide.

For each candidate pattern:
1. List the raw learning files that contain evidence
2. Describe the pattern clearly
3. Explain why it matters (what goes wrong without it)
4. Suggest a concrete rule or convention

### Step 4: Present Candidates

For each candidate pattern, present to the user:

```
Pattern: {name}
Evidence: Found in {N} sessions: {file1}, {file2}, {file3}
Description: {what the pattern is}
Why it matters: {what goes wrong without it}
Suggested rule: {concrete, actionable rule}

Promote to learnings/patterns/? [y/n]
```

Wait for user approval on each one.

### Step 5: Promote Approved Patterns

For each approved pattern:

1. Write to `learnings/patterns/{slug}.md`:
   ```markdown
   # {Pattern Name}

   **Identified:** {date}
   **Evidence:** {list of raw learning files}

   ## Pattern

   {Description of what the pattern is}

   ## Why It Matters

   {What goes wrong without this pattern}

   ## Rule

   {Concrete, actionable rule to follow}
   ```

2. Note patterns NOT promoted (and why) for future reference

### Step 6: Summary

Announce:
- Total raw learnings analyzed: N
- Candidate patterns found: N
- Patterns promoted: N
- Suggest: "Promoted patterns are in `learnings/patterns/`. Reference them in CLAUDE.md for automatic loading."
