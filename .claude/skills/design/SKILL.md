---
name: design
description: Use after requirements are approved to produce design.md. Dispatches scout subagents to explore the codebase, evaluates feasibility and scalability, and designs a solution that works reliably — not just one that works.
---

# Design

STARTER_CHARACTER = 🏛️

When starting, announce: "🏛️ Using DESIGN skill — Designing the solution"

## Dependency Check

### Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

- Check for `requirements.md` in `${SPEC_DIR}`
- Verify Status is "Approved"
- If missing or not approved: **STOP** and tell the user: "No approved requirements.md found. Run `/review-requirements` first."

## Phase 1: Research the Codebase

**Before designing anything, understand what exists.** Use scout subagents to explore — do NOT read all the code yourself (protect the context window).

Dispatch these scout subagents in parallel using the Agent tool with `subagent_type: "scout"`:

1. **Architecture scout** — "Explore the codebase structure. How is it organized? What layers exist (routes, services, DAOs, etc.)? What patterns are established? Where would [feature X] fit?"

2. **Related code scout** — "Find existing code related to [feature domain]. What interfaces, models, and services already exist that this must work with? What dependencies would this introduce?"

3. **Integration scout** — "Identify integration points for [feature X]. What other systems/services will this interact with? What data flows exist? What tests cover the affected areas?"

Read `agent_docs/index.md` and applicable convention docs for established patterns.

**Output:** Present a research summary to the user before proceeding to design. Include:
- Relevant existing code and patterns found
- Integration points identified
- Constraints discovered that weren't in requirements

Wait for user confirmation before moving to Phase 2.

## Phase 2: Design for Reliability

Design the solution with this hierarchy of priorities:

### 1. Correctness First
- Does this handle all the acceptance criteria?
- What happens when inputs are invalid, missing, or unexpected?
- What are the failure modes and how does each one recover?

### 2. Modularity
- Can each piece be understood, tested, and changed independently?
- Are responsibilities clearly separated?
- Would a new team member understand where to find things?
- Don't create abstractions for the sake of it — but don't create monoliths either

### 3. Scalability
- Will this work with 10x the current data/traffic?
- Are there queries that degrade with data growth?
- Are there operations that should be async/background?
- Don't over-engineer — but flag known scaling limits

### 4. Buildability
- What needs to exist before this can work? (migrations, configs, dependencies)
- What's the build order? What blocks what?
- Are there hard parts that should be spiked first?

### Things to Explicitly Address

- **What could go wrong** — not just happy path, but failure modes, race conditions, edge cases
- **What we're NOT building** — explicit boundaries prevent scope creep during implementation
- **Why this approach over alternatives** — document the tradeoffs so future sessions understand the reasoning

## Phase 3: Write design.md

Use `specs/_templates/design.md` as the structure. Fill in:

### Technical Approach
High-level description. One paragraph that someone unfamiliar with the code could read and understand the direction.

### Architecture Decisions
Table format — for each decision:

| Decision | Options Considered | Choice | Rationale |
|----------|-------------------|--------|-----------|
| Where to put X | Service layer / Route / New module | Service layer | Matches existing patterns, keeps routes thin |

### Data Model
New or modified tables, columns, relationships. Reference `/db-migration` for how changes will be applied.

### API Design
New or modified endpoints. Reference `/api-route` for how they'll be built.

### Error Handling
Expected failure modes and recovery strategy for each.

### Security Considerations
Auth, validation, data exposure risks.

### Build Dependencies
What must exist before implementation can start:
- Migrations needed
- Config/env changes
- External service setup
- New dependencies to install

## Phase 4: Present for Review

- Show the complete design.md
- Highlight risky areas or tradeoffs
- Call out anything that needs user input
- **Do not auto-advance** — wait for the user

**Completion:**
- Announce: "🏛️ Design draft written to design.md"
- Suggest: "Run `/review-design` to walk through and approve."

## Rules

- **Always use scout subagents for research.** Never read the entire codebase yourself — it bloats your context and leaves no room for design thinking.
- **Never skip the research phase.** A design without codebase understanding is fiction.
- **Design for how it should work, not just how it could work.** "It works" is the minimum bar, not the goal.
- **Every decision needs a "why."** If you can't explain why, you haven't thought about it enough.
- **Flag risks explicitly.** A design that hides complexity is worse than one that admits it.
