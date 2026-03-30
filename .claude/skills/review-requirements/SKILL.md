---
name: review-requirements
description: Use after `/synthesize` or `/brainstorm` produces requirements.md. Interactive walkthrough for user approval before moving to `/design`.
---

# Review Requirements

STARTER_CHARACTER = 🔍

When starting, announce: "🔍 Using REVIEW-REQUIREMENTS skill — Walking through requirements"

## Dependency Check

### Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

Before anything else, verify requirements exist:
- Check for `requirements.md` in `${SPEC_DIR}`
- If missing: **STOP** and tell the user: "No requirements.md found. Run `/brainstorm` → `/synthesize` first."

## Process

### Step 1: Read Requirements

Read `requirements.md` and identify all sections.

### Step 2: Walk Through Each Section

Present each section one at a time and ask for confirmation:

1. **Problem Statement**
   - Present the problem statement
   - Ask: "Does this capture the problem accurately?"
   - Wait for user response

2. **User Stories**
   - Present each user story
   - Ask: "Anything missing or to adjust?"
   - Wait for user response

3. **Acceptance Criteria**
   - Present each criterion
   - Ask: "Anything to add or change?"
   - Wait for user response

4. **Constraints**
   - Present constraints
   - Ask: "Any other constraints?"
   - Wait for user response

5. **Out of Scope** (if present)
   - Present out-of-scope items
   - Ask: "Agree with these exclusions?"
   - Wait for user response

6. **Open Questions** (if present)
   - Present open questions
   - Ask: "Can we resolve any of these now?"
   - Wait for user response

### Step 3: Record Adjustments

For each change the user requests:
1. Update `requirements.md` inline with the adjustment
2. If `brainstorm/chunks/` exists in the spec folder:
   - Save a DECISION chunk recording the change
   - Use the standard chunk saving process: scan for highest ID, increment, write file
   - Type: DECISION
   - Content: what was changed and why
   - Context: "Decided during requirements review"

### Step 4: Final Confirmation

- Present a summary of all changes made
- Ask: "Requirements complete — ready to approve?"
- **Gate:** User must explicitly confirm

### Step 5: Mark as Approved

- Update the `Status` field in `requirements.md` from "Draft" to "Approved"
- Announce: "🔍 Requirements approved. Status updated to Approved."
- Suggest: "Run `/spec-driven-dev` to proceed with design and tasks."
