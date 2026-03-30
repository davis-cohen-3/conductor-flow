---
name: synthesize
description: Convert brainstorm chunks into a structured requirements.md. Use after completing a brainstorm session.
---

# Synthesize

STARTER_CHARACTER = 📝

When starting, announce: "📝 Using SYNTHESIZE skill — Converting brainstorm data to requirements"

## Dependency Check

### Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

Before anything else, verify brainstorm data exists:
- Check for `brainstorm/synthesis.md` in `${SPEC_DIR}`
- Check for `brainstorm/chunks/` directory with at least one chunk file
- If either is missing: **STOP** and tell the user: "No brainstorm data found. Run `/brainstorm` first."

## Process

### Step 1: Read Brainstorm Data

1. Read `brainstorm/synthesis.md` for the high-level overview
2. Read all chunk files in `brainstorm/chunks/` for detailed context
3. Categorize chunks by type: IDEA, QUESTION, CONSTRAINT, DECISION, RESEARCH, INSIGHT

### Step 2: Map Chunks to Requirements Sections

Use this mapping to organize brainstorm output into requirements structure:

| Chunk Types | Requirements Section |
|-------------|---------------------|
| QUESTION + CONSTRAINT chunks | **Problem Statement** — what problem, why now, what boundaries |
| IDEA chunks | **User Stories** — translate ideas into user-facing stories |
| DECISION chunks | **Acceptance Criteria** — concrete, testable criteria from decisions |
| CONSTRAINT chunks | **Constraints** — technical, timeline, scope limitations |
| Unresolved QUESTION chunks | **Open Questions** — items still needing answers |

Additionally:
- RESEARCH and INSIGHT chunks inform all sections — use them to add specificity and grounding
- If the synthesis.md mentions out-of-scope items, include an **Out of Scope** section

### Step 3: Write Requirements

1. Copy `specs/_templates/requirements.md` to the spec folder (or use existing if present)
2. Replace placeholders: `{FEATURE_NAME}`, `{DATE}`, `{ISSUE_NUMBER}`
3. Fill in each section using the mapped chunk data
4. Set status to "Draft"

### Step 4: Present to User

- Show the complete requirements.md content
- Highlight any sections that feel thin or uncertain
- Call out open questions that still need resolution
- **Do not auto-advance** — wait for the user to review

**Completion:**
- Announce: "📝 Requirements draft written to requirements.md"
- Suggest: "Run `/review-requirements` to walk through and approve, or edit directly."
