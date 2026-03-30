---
name: update-docs
description: Use before creating a PR. Reviews what changed on the branch and updates agent_docs, CLAUDE.md, and README.md to reflect the current state of the codebase. Must run before every PR.
---

# Update Docs

STARTER_CHARACTER = 📄

When starting, announce: "📄 Using UPDATE-DOCS skill — Syncing documentation with code changes"

## When to Run

**Before every PR.** This is not optional. Stale docs are worse than no docs — they actively mislead future agents.

## Process

### Step 1: Identify What Changed

Use git to understand the scope of changes on this branch:

```bash
# What files changed vs main
git diff main...HEAD --name-only

# Summary of changes
git diff main...HEAD --stat
```

Categorize changes:
- New files added
- Files modified
- Files deleted
- What domain (API, data layer, frontend, infra, etc.)

### Step 2: Check Each Doc for Staleness

Read `agent_docs/index.md` for the routing table. For each doc listed, check if the branch changes affect it:

| Change Type | Docs to Check |
|-------------|---------------|
| New/modified API endpoint | `api-conventions.md` |
| New/modified auth logic | `auth.md` |
| Schema changes, migrations | `db-conventions.md` |
| New module, layer, or service | `architecture.md` |
| New error types or handling patterns | `error-handling.md` |
| New/modified external service integration | `connectors.md` |
| New background jobs or webhooks | `async-jobs.md` |
| New test patterns, fixtures, or conventions | `testing.md` |
| New anti-patterns discovered or style changes | `code-quality.md` |
| Logging, Sentry, or observability changes | `observability.md` |
| Security headers, CORS, or secrets changes | `security.md` |
| Infra, deploy, or GCP changes | `deployments.md` |
| New shell commands, env vars, or setup steps | `CLAUDE.md` |
| New features, setup changes, or public-facing changes | `README.md` |

### Step 3: Read the Code, Then Update

For each doc that needs updating:

1. **Read the actual code** that changed — don't guess from file names
2. **Read the current doc** to understand structure and style
3. **Update the doc** to reflect the new reality:
   - Add new patterns, endpoints, tables, conventions
   - Update examples that reference changed code
   - Remove references to deleted code
   - Keep the same style as the rest of the doc

### Step 4: Check for Contradictions

After updating, verify:
- [ ] No doc references files/functions/classes that were renamed or deleted
- [ ] Code examples in docs match actual code
- [ ] No contradictions between different docs (e.g., architecture.md says one layer structure, api-conventions.md implies another)
- [ ] `agent_docs/index.md` routing table is accurate (no missing docs, no dead links)
- [ ] CLAUDE.md shell commands still work
- [ ] README.md reflects current features, setup steps, and project state

### Step 5: Report

Announce what was updated:

```
📄 Docs updated:
- agent_docs/api-conventions.md — added POST /items/{id}/archive endpoint
- agent_docs/db-conventions.md — updated with new orders table schema
- CLAUDE.md — added ORDER_SERVICE_URL env var
- README.md — added new feature to feature list

No updates needed:
- architecture.md — no structural changes
- testing.md — no new test patterns
```

## Rules

- **Only update docs for things that actually changed.** Don't rewrite docs that are already accurate.
- **Match existing style.** If the doc uses tables, use tables. If it uses code blocks, use code blocks.
- **Don't add aspirational docs.** Document what IS, not what should be.
- **If a doc doesn't exist yet but should** (e.g., a new domain area), create it following the two-section format (This Project + Playbook) and add it to `agent_docs/index.md`.
