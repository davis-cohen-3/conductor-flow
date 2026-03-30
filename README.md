# conductor-flow

A portable kit for AI-assisted development with Claude Code. Skills, agents, rules, hooks, and templates that make every coding session maximally effective.

Built for [Conductor](https://conductor.melty.sh) workspaces but works with any Claude Code setup.

## What's Inside

| Component | Location | Purpose |
|-----------|----------|---------|
| **Skills** (25) | `.claude/skills/` | Step-by-step workflows (brainstorm, TDD, QA, etc.) |
| **Agents** (7) | `.claude/agents/` | Specialized subagents (scout, builder, reviewers) |
| **Rules** (4) | `.claude/rules/` | Always-loaded constraints |
| **Hooks** (7) | `.claude/hooks/` | Mechanical quality gates |
| **Spec templates** | `specs/_templates/` | Requirements, design, tasks, QA report |
| **Agent docs** (13) | `agent_docs/` | Convention docs (playbook + project config) |
| **Learnings** | `learnings/` | Session learning capture and pattern promotion |
| **Examples** | `examples/` | Stack-specific CLAUDE.md and hooks |

## Quick Start

### Option 1: Install into existing project

```bash
git clone https://github.com/daviscohen/conductor-flow.git /tmp/conductor-flow
/tmp/conductor-flow/install.sh /path/to/your/project
```

### Option 2: Manual setup

1. Copy `.claude/` into your project
2. Copy `specs/` and `learnings/` directories
3. Copy `agent_docs/` directory
4. Copy `CLAUDE.md.template` → `CLAUDE.md` and fill in your project details
5. Run `/fill-docs` to populate agent_docs with your project's conventions

### Option 3: Conductor workspace

Add to your Conductor workspace config and run `conductor/setup_workspace.sh`.

## The Separation

```
Skills (workflows)     → .claude/skills/     → Step-by-step procedures (HOW)
Docs (conventions)     → agent_docs/         → Patterns, standards, reference (WHAT)
Rules (constraints)    → .claude/rules/      → Always-loaded, short, universal
Hooks (enforcement)    → .claude/hooks/      → Mechanical quality gates
```

Skills are reusable across projects. Conventions stay project-specific.

## Workflow Pipeline

```
/new-issue → /brainstorm → /synthesize → /review-requirements
  → /design → /review-design → /tasks
  → implement with /tdd, /api-route, /dao, etc. → /eval
```

## Skills

### Spec Pipeline
| Skill | Purpose |
|-------|---------|
| `/new-issue` | Create branch + spec folder with templates |
| `/brainstorm` | 3-phase: discuss → explore → evaluate |
| `/synthesize` | Convert brainstorm → requirements.md |
| `/review-requirements` | Interactive walkthrough + approval |
| `/design` | Produce design.md from approved requirements |
| `/review-design` | Interactive walkthrough + approval |
| `/tasks` | Decompose design into implementable tasks |

### Implementation
| Skill | Purpose |
|-------|---------|
| `/tdd` | Red → green → refactor (complex backend) |
| `/api-route` | Scaffold route with auth, validation, tests |
| `/dao` | Database queries, transactions, data access |
| `/db-migration` | Plan + execute schema changes safely |
| `/dev-script` | Bash/Python utility scripts and tooling |
| `/frontend` | React components, pages, hooks, forms |
| `/test` | Write tests for existing code |
| `/mcp-server` | Scaffold new FastMCP server |
| `/mcp-tool` | Add tool to existing MCP server |
| `/domain-skill` | Template for project-specific workflow skills |

### Quality & Ops
| Skill | Purpose |
|-------|---------|
| `/eval` | Post-implementation validation + reviewer dispatch |
| `/qa-browser` | Browser-based UI verification (Playwright) |
| `/prod-logs` | Investigate production issues via GCP Cloud Logging |
| `/local-logs` | Investigate local dev issues via log files |

### Session Management
| Skill | Purpose |
|-------|---------|
| `/save-history` | Save session context at ~60% context usage |
| `/learnings` | Identify recurring patterns, promote to permanent |
| `/fill-docs` | Auto-populate agent_docs from codebase exploration |
| `/update-docs` | Sync docs with code changes (run before PRs) |

## Agents

| Agent | Model | Purpose |
|-------|-------|---------|
| `pre-commit-reviewer` | sonnet | Check diff for anti-patterns |
| `scout` | sonnet | Read-only researcher |
| `builder` | sonnet | Focused TDD builder |
| `reviewer-logic` | sonnet | Spec compliance check |
| `reviewer-quality` | sonnet | DRY, naming, test quality |
| `reviewer-security` | sonnet | OWASP top 10, auth, validation |
| `reviewer-perf` | sonnet | N+1, blocking I/O, leaks |

## Agent Docs

13 convention docs, each with two sections: **This Project** (project-specific config, fill per project) and **Playbook** (opinionated patterns, ships pre-filled).

| Doc | Scope |
|-----|-------|
| `architecture.md` | System layout, layers, file structure |
| `api-conventions.md` | REST patterns, response format, routes |
| `auth.md` | Authentication, authorization, tokens |
| `backend-patterns.md` | Managers, DAOs, layer boundaries |
| `connectors.md` | External API wrappers, retry, circuit breaker |
| `async-jobs.md` | Background jobs, webhooks, idempotency |
| `db-conventions.md` | Schema patterns, queries, migrations |
| `error-handling.md` | Exception hierarchy, error responses |
| `observability.md` | Logging, Sentry, health checks |
| `security.md` | Validation, CORS, secrets, injection prevention |
| `testing.md` | Test runner, fixtures, coverage |
| `code-quality.md` | Style, naming, structure |
| `deployments.md` | CI/CD, containers, rollbacks |

Run `/fill-docs` to auto-populate the "This Project" sections by exploring your codebase.

## Learnings System

1. **Capture**: `/save-history` extracts learnings to `learnings/raw/`
2. **Promote**: `/learnings` finds recurring patterns, suggests promotion with user approval
3. **Apply**: Promoted patterns in `learnings/patterns/` are referenced by CLAUDE.md

## Customization

### Adding project-specific hooks

See `examples/python-fastapi/hooks/` for examples. Register hooks in `.claude/settings.json`.

### Writing convention docs

Each doc in `agent_docs/` has a "This Project" section (fill per project) and a "Playbook" section (stable patterns). Run `/fill-docs` to auto-populate, or edit the "This Project" sections manually. Update `agent_docs/index.md` when adding new docs.

## License

MIT
