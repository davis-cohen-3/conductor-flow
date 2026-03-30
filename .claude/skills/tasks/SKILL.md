---
name: tasks
description: Use after design is approved to decompose into implementable tasks. Each task is sized for one agent at 60% context window. Maps each task to the right implementation skill.
---

# Tasks

STARTER_CHARACTER = 📦

When starting, announce: "📦 Using TASKS skill — Decomposing design into agent-sized tasks"

## Dependency Check

### Locate Active Spec

> **Locate active spec:** Read `.claude/references/locate-spec.md` for the standard pattern. Sets `${SPEC_DIR}` based on current branch.

- Check for `design.md` in `${SPEC_DIR}`
- Verify Status is "Approved"
- If missing or not approved: **STOP** and tell the user: "No approved design.md found. Run `/review-design` first."

## Core Principle: One Agent, One Task, 60% Context

Every task must be completable by a single agent within 60% of the context window. This means:

- **Small scope** — a task that touches more than 5 files is probably too big
- **Self-contained** — the task description + relevant docs + code reads must fit in 60% context
- **Clear inputs and outputs** — the agent knows exactly what to build and how to verify it's done
- **No ambiguity** — if the agent would need to make architectural decisions, the task is under-specified

### Sizing Heuristic

Think about what the agent needs to load into context:
- Task description and acceptance criteria
- Relevant convention docs from agent_docs/
- Existing code it needs to read (patterns to match, interfaces to implement)
- Tests it needs to write
- The code it will produce

If all of that exceeds ~60% of context, **split the task**.

### Split Signals

Split when:
- Task requires reading more than 3-4 existing files to understand context
- Task has multiple distinct deliverables (migration + DAO + route + tests)
- Description is longer than 5-6 sentences
- Task requires multiple types of work (e.g., schema change AND API endpoint AND frontend)

## Process

### Step 1: Read Context

1. Read `requirements.md` for acceptance criteria
2. Read `design.md` for architecture decisions and build dependencies
3. Identify the natural build order from the design's dependency graph

### Step 2: Identify Task Boundaries

Break the design along these natural seams:

| Seam | Example |
|------|---------|
| Data layer first | Migration → DAO methods → Service logic |
| API layer | Route + request/response models |
| Frontend | Component + hooks + wiring |
| Infrastructure | Config, env, external service setup |
| Testing | Integration tests that span components |

Each seam typically produces 1-3 tasks.

### Step 3: Map Tasks to Skills

Every task should specify which skill the implementing agent should use:

| Task Type | Skill | Notes |
|-----------|-------|-------|
| Database schema changes | `/db-migration` | Forward-only, backfills in same file |
| Queries, DAO methods | `/dao` | Transactions, atomicity |
| API endpoints | `/api-route` | Thin routes, service delegation |
| Complex backend logic | `/tdd` | Test-first for complex code |
| Simple backend code | `/test` | Write code, then tests |
| Frontend components | `/frontend` | Component patterns |
| Dev scripts/tooling | `/dev-script` | Bash or Python |
| MCP tools | `/mcp-tool` | FastMCP patterns |

### Step 4: Write tasks.md

Use `specs/_templates/tasks.md` as the structure. For each task:

```markdown
## Task N: {Short title}

**Skill:** `/skill-name`
**Depends on:** Task M (if any)
**Estimated context:** {light / medium / heavy}

### Description
{2-3 sentences max. What to build and why.}

### Files to Change
- `path/to/file.py` — {what changes}
- `path/to/test_file.py` — {what to test}

### Acceptance Criteria
- [ ] {Criterion 1 — specific, testable}
- [ ] {Criterion 2}

### Notes
{Implementation hints, patterns to match, docs to read. Optional.}
```

### Context Estimation Guide

| Estimate | Meaning | Files Changed | Approx. Context Load |
|----------|---------|---------------|---------------------|
| Light | Simple, few files, clear pattern | 1-2 | ~20% context |
| Medium | Multiple files, some complexity | 3-4 | ~40% context |
| Heavy | At the limit, complex logic | 5 | ~55% context |

If a task would be "very heavy" (>5 files, >60% context), **split it**.

### Step 5: Define Build Order

List tasks in execution order. Identify:
- Which tasks can run in parallel (no dependencies between them)
- Which tasks must be sequential (later task depends on earlier task's output)

```markdown
## Build Order

### Phase 1 (parallel)
- Task 1: Create migration
- Task 2: Set up config

### Phase 2 (after Phase 1)
- Task 3: Write DAO methods (needs migration from Task 1)

### Phase 3 (after Phase 2)
- Task 4: Write API route (needs DAO from Task 3)
- Task 5: Write frontend component (can start after Task 4)
```

### Step 6: Verify Coverage

Cross-check tasks against acceptance criteria from requirements.md:

| Acceptance Criterion | Covered By |
|---------------------|------------|
| {criterion from requirements} | Task N |

Every criterion must be covered. If any are missing, add tasks.

### Step 7: Present for Review

- Show the complete tasks.md
- Highlight the build order and parallelization opportunities
- Call out any tasks that are borderline on context sizing
- **Do not auto-advance** — wait for the user

**Completion:**
- Announce: "📦 Tasks written to tasks.md — {N} tasks across {M} phases"
- Suggest: "Start implementation with the first task, or assign tasks to builder agents."

## Rules

- **Never create a task without a skill mapping.** The implementing agent needs to know which workflow to follow.
- **Never create a task that requires architectural decisions.** Those belong in design.md, not in implementation.
- **When in doubt, split.** Two small tasks are always better than one that might blow the context window.
- **Tasks are instructions, not prose.** Keep them terse and actionable. The agent doesn't need a story — it needs a spec.
