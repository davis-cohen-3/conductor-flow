---
name: fill-docs
description: Use when starting a new project or onboarding an existing one to fill in agent_docs/ convention templates by exploring the codebase. Discovers stack, patterns, and conventions automatically.
---

# Fill Docs

STARTER_CHARACTER = 📖

When starting, announce: "📖 Using FILL-DOCS skill — Discovering project conventions"

## When to Use

- Setting up a new project with agent_docs/
- Onboarding an existing codebase that has unfilled "This Project" sections
- After major architectural changes that invalidate existing docs

## Usage

```
/fill-docs                    # Fill all unfilled docs
/fill-docs architecture       # Fill a specific doc
/fill-docs /path/to/project   # Explore a different project directory
```

## Doc Structure

Every doc in agent_docs/ has two sections:

- **This Project** (top) — Project-specific config. Contains `{placeholder}` values to fill per project. Pre-filled with Python/FastAPI/PostgreSQL defaults.
- **Playbook** (bottom) — Opinionated patterns. Ships pre-filled. Stable across projects — only modify when your approach differs.

**`/fill-docs` fills the "This Project" sections only. Never modify the Playbook sections.**

## Full Doc Inventory

| Doc | What to Fill |
|-----|-------------|
| architecture.md | System overview, stack table, file structure, domain concepts |
| api-conventions.md | Route organization, status codes, versioning |
| auth.md | Auth mechanism, token library, OAuth provider, public paths |
| backend-patterns.md | Framework, layer structure, event bus, base paths |
| connectors.md | External service table (name, base URL, rate limits, timeouts) |
| async-jobs.md | Scheduler, job list, webhook endpoints |
| db-conventions.md | Database, driver, migration tool, schema conventions |
| error-handling.md | Base exception class, exception module, handler decorator |
| observability.md | Logger module, Sentry config, request ID header |
| security.md | CORS env var, required env vars, linters, encryption |
| testing.md | Test runner, commands, structure, fixtures |
| code-quality.md | Formatter, linter, type checker, pre-commit hooks |
| deployments.md | Cloud provider, project ID, services table, access commands |

## Phase 1: Setup

### Copy Docs to Target Project

If the target project doesn't have agent_docs/ yet:

1. Create `agent_docs/` directory
2. Copy all 13 docs + `index.md` + `README.md` from conductor-flow's `agent_docs/`

If agent_docs/ already exists, skip docs that already have filled "This Project" sections.

### Inventory

Check which docs need filling:

1. Read `agent_docs/index.md` for the full doc list
2. Read each doc's "This Project" section
3. Classify each as:
   - **Filled** — has real project values (skip unless user asks to refresh)
   - **Unfilled** — still has `{placeholder}` values
   - **Missing** — referenced in index but file doesn't exist

Present the inventory:

```
📖 Agent docs status:

  ✅ architecture.md — filled
  ✅ backend-patterns.md — filled
  ⬜ auth.md — needs filling (3 placeholders)
  ⬜ connectors.md — needs filling (service table empty)
  ...

Filling N docs. This will take a few minutes.
```

Wait for user confirmation before proceeding.

## Phase 2: Explore the Codebase

**Use scout subagents to discover conventions — do NOT read the entire codebase yourself.**

Dispatch scouts in parallel based on which docs need filling. Each scout should return concrete findings with file paths and code excerpts.

### Scout assignments by doc

**For architecture.md:**
- "Explore the project structure. What are the top-level directories and their purposes? What layers exist? How do they communicate? What are the main domain concepts? **Build the module map**: scan `src/api/` for route files, `src/core/` for managers and DAOs, `src/connectors/` for external API wrappers. List every domain as a column and every layer as a row. Also identify cross-domain event flows (which managers emit events that other managers subscribe to)."

**For api-conventions.md:**
- "Explore the API layer. What framework? Response envelope format? Route organization? Status codes? URL naming patterns? Show 2-3 representative endpoints."

**For auth.md:**
- "Find the auth setup. What token library? Password hashing? OAuth provider? What are the public paths? Where is the auth middleware?"

**For connectors.md:**
- "Find all external API integrations. What services are called? What connector classes exist? What are the rate limits and timeouts?"

**For db-conventions.md:**
- "Explore the database layer. What database and driver? Migration tool? Schema naming conventions? Primary key type? Connection pooling config?"

**For error-handling.md:**
- "Find the exception hierarchy. Base class? Specialized exceptions? HTTP status mapping? Where are exceptions defined?"

**For testing.md:**
- "Explore the test setup. Runner? Directory structure? Fixtures? How to run tests? Naming convention?"

**For observability.md:**
- "Find the logging setup. Logger module path? Log prefixes? Sentry config? Request ID header?"

**For deployments.md:**
- "Find deployment config. Cloud provider? Project ID? Services? CI/CD pipeline? Access commands?"

## Phase 3: Fill Each Doc

For each doc that needs filling:

1. Read the doc's "This Project" section
2. Replace every `{placeholder}` with real, discovered values
3. If a setting doesn't apply, replace with `N/A — {reason}`
4. **Never modify the Playbook section** unless the project's approach contradicts it

### Filling rules

- **Be specific, not generic.** Write `pytest` not `{test runner}`. Write `ruff check .` not `{command}`.
- **Include real values** from the codebase — actual paths, actual class names, actual commands.
- **Cross-reference, don't duplicate.** If one doc already covers a topic, point to it.
- **Flag gaps.** If a convention should exist but doesn't, note it as a recommendation in the summary.

## Phase 3.5: Generate Layer Rules

After filling `architecture.md`, use the discovered file structure to generate `.claude/layer_rules.json` — the config for the `check_layer_deps.py` hook that enforces layer boundaries at write-time.

1. Read the filled architecture.md module map to identify layers and their paths
2. Generate the rules file based on discovered structure:

```json
{
  "layers": {
    "api": {
      "paths": ["src/api/"],
      "can_import": ["core/*_manager", "core/models", "infra/"],
      "cannot_import": ["core/dao/", "connectors/"]
    },
    "manager": {
      "paths": ["src/core/*_manager.py"],
      "can_import": ["core/dao/", "core/models", "connectors/", "infra/"],
      "cannot_import": ["api/"]
    },
    "dao": {
      "paths": ["src/core/dao/"],
      "can_import": ["core/models", "infra/"],
      "cannot_import": ["connectors/", "api/", "core/*_manager"]
    },
    "connector": {
      "paths": ["src/connectors/"],
      "can_import": ["core/models", "infra/"],
      "cannot_import": ["core/dao/", "api/", "core/*_manager"]
    }
  }
}
```

3. Adjust paths to match the actual project structure (the above is the default for `src/{api,core,connectors,infra}`)
4. If the project uses a different layout (e.g., `app/routes/`, `app/services/`), map accordingly
5. If no clear layer structure exists, skip this step and note it as a recommendation

## Phase 4: Verify & Present

After filling all docs:

1. Re-read `agent_docs/index.md` — verify every referenced doc exists
2. Check for cross-doc consistency (same exception names, same layer terminology)
3. Present a summary:

```
📖 Filled 8 docs:

  architecture.md — FastAPI monolith, src/{api,core,connectors,infra} structure
  auth.md — python-jose JWT, argon2-cffi, no OAuth provider
  db-conventions.md — PostgreSQL, asyncpg, custom migration runner
  ...

Recommendations:
  - No formatter configured — consider adding ruff format
  - Missing index on frequently-queried column X
```

4. **Do not auto-commit.** Let the user review the filled docs.

## For New Projects (No Existing Code)

If the codebase is empty or minimal:

1. Copy all docs from conductor-flow's agent_docs/
2. Ask the user about their stack choices
3. Fill "This Project" sections with conventions based on their choices
4. Mark docs as "initial — will be refined as the codebase grows"

## Rules

- **Always use scout subagents for exploration.** Never read the whole codebase in your main context.
- **Only fill "This Project" sections.** The Playbook sections ship ready to use.
- **Discover, don't invent.** Document what the project does, not what you think it should do.
- **Cross-reference, don't duplicate.** Point to other docs rather than repeating content.
- **One pass, not perfection.** Get 80% right on the first fill. The user will refine.
