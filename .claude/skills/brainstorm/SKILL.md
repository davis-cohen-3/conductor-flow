---
name: brainstorm
description: Use when starting work on a new feature or exploring a problem space. Guides through 3 phases — discussion (no tools), exploration (codebase research), and evaluation (completeness check) — producing brainstorm chunks for /synthesize.
---

# Brainstorm

STARTER_CHARACTER = 🧠

When starting, announce: "🧠 Using BRAINSTORM skill — Subphase 1: Discussion"

## Dependency Check

### Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

Before anything else, verify the spec folder exists:
- Use `${SPEC_DIR}` from the locate step above
- If no spec folder found: **STOP** and tell the user: "No spec folder found. Run `/new-issue {name}` first."

## Setup

1. Create `brainstorm/` and `brainstorm/chunks/` inside the spec folder if they don't exist
2. Copy `specs/_templates/brainstorm/checklist.md` to `${SPEC_DIR}/brainstorm/checklist.md`

## Subphase 1 — Discussion

**Goal:** Understand the problem space through conversation.

**Rules:**
- NO code exploration tools (no Read, Grep, Glob, WebSearch)
- Pure conversation — ask questions, explore ideas, challenge assumptions
- Play devil's advocate, suggest alternatives, probe edge cases

**After each significant exchange, save a chunk:**
- **IDEA**: potential approaches or solutions
- **QUESTION**: open questions needing answers
- **CONSTRAINT**: limitations or boundaries identified

**Chunk saving process:**
1. Scan `brainstorm/chunks/` for highest existing ID (files named `NNN_type_slug.md`)
2. Increment to get next ID (or start at 001)
3. Write file as `{ID}_{type}_{slug}.md` using the chunk template format from `specs/_templates/brainstorm/chunk_template.md`
4. Fill in: ID, today's date, type, status as "active", content, and context

**Phase transition:**
- Suggest moving to exploration when the problem space feels well understood
- Say something like: "I think we have a good grasp of the problem space. Ready to explore the codebase?"
- User explicitly triggers transition with "let's explore" or similar
- Announce: "🧠 Moving to Subphase 2: Exploration"

## Subphase 2 — Exploration

**Goal:** Investigate the codebase based on discussion context.

**Rules:**
- Full tool access (Read, Grep, Glob, WebSearch)
- Focus exploration on areas relevant to the discussion
- Validate assumptions from discussion against actual code

**Save chunks as findings emerge:**
- **RESEARCH**: findings from codebase exploration
- **INSIGHT**: realizations about existing patterns, unexpected discoveries

Use the same chunk saving process as Subphase 1.

**Phase transition:**
- Suggest moving to evaluation when exploration feels complete
- Say something like: "I think we've covered the relevant areas. Ready to evaluate?"
- User explicitly triggers transition with "let's evaluate" or similar
- Announce: "🧠 Moving to Subphase 3: Evaluation"

## Subphase 3 — Evaluation

**Goal:** Review completeness and synthesize findings.

**Process:**
1. Read `brainstorm/checklist.md`
2. Walk through each section with the user:
   - **Problem Understanding**: Is the core problem clear? Pain points identified? Success criteria defined?
   - **Scope**: In-scope and out-of-scope items listed? Edge cases considered?
   - **Technical Context**: Existing patterns understood? Integration points identified? Constraints documented?
   - **Validation**: Key decisions made? Open questions resolved or deferred?
3. Mark items complete in the checklist as you go
4. For any gaps, discuss and save additional chunks as needed

**Gate:** All checklist items should be satisfied. Use judgment — flexible, no minimum idea count. Simple problems need less exploration than complex ones.

**Synthesis:**
1. Read all chunks from `brainstorm/chunks/`
2. Generate `brainstorm/synthesis.md` with:
   - Summary of the problem
   - Key ideas explored
   - Decisions made
   - Open questions remaining
   - Recommended next steps
3. Mark checklist as complete: "Ready for requirements: [x] Yes"

**Completion:**
- Announce: "🧠 Brainstorm complete. Synthesis saved to brainstorm/synthesis.md"
- Suggest: "Run `/synthesize` to convert this into requirements.md"
