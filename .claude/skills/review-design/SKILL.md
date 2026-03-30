---
name: review-design
description: Use after `/design` produces design.md. Interactive walkthrough for user approval before moving to `/tasks`.
---

# Review Design

STARTER_CHARACTER = 🔍

When starting, announce: "🔍 Using REVIEW-DESIGN skill — Walking through design"

## Dependency Check

### Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

Before anything else, verify design exists:
- Check for `design.md` in `${SPEC_DIR}`
- If missing: **STOP** and tell the user: "No design.md found. Run `/design` first."

## Process

### Step 1: Read Design

Read `design.md` and identify all sections.

### Step 2: Walk Through Each Section

Present each section one at a time and ask for confirmation:

1. **Technical Approach**
   - Present the technical approach
   - Ask: "Does this approach work? Any concerns?"
   - Wait for user response

2. **Architecture Decisions**
   - Present each decision with options considered and rationale
   - Ask: "Any concerns with these decisions?"
   - Wait for user response

3. **Data Model** (if present)
   - Present the data model
   - Ask: "Does this cover your needs?"
   - Wait for user response

4. **API Design** (if present)
   - Present endpoints, interfaces, contracts
   - Ask: "Any issues with the API design?"
   - Wait for user response

5. **Error Handling**
   - Present error handling approach
   - Ask: "Anything missing in error handling?"
   - Wait for user response

6. **Security Considerations**
   - Present security considerations
   - Ask: "Any security concerns not addressed?"
   - Wait for user response

### Step 3: Record Adjustments

For each change the user requests:
1. Update `design.md` inline with the adjustment
2. If `brainstorm/chunks/` exists in the spec folder:
   - Save a DECISION chunk recording the change
   - Use the standard chunk saving process: scan for highest ID, increment, write file
   - Type: DECISION
   - Content: what was changed and why
   - Context: "Decided during design review"

### Step 4: Final Confirmation

- Present a summary of all changes made
- Ask: "Design complete — ready to approve?"
- **Gate:** User must explicitly confirm

### Step 5: Mark as Approved

- Update the `Status` field in `design.md` from "Draft" to "Approved"
- Announce: "🔍 Design approved. Status updated to Approved."
- Suggest: "Run `/tasks` to decompose into implementable tasks."
