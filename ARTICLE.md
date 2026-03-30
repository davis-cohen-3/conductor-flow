# conductor-flow: A Spec-Driven Development Kit for Claude Code

**An open-source agent harness and spec-driven development kit that gives Claude Code structured workflows, mechanical guardrails, and project memory.**

---

If you're using Claude Code (or any AI coding agent), you've probably noticed the gap between what it *can* do and what it *consistently* does. It can write great code. It can also silently swallow exceptions, violate your architecture, and ignore conventions it was told about three messages ago.

conductor-flow is a development kit that closes that gap. It's not a product — it's a set of plain-text files (markdown skills, Python hooks, agent definitions, spec templates) that you install into your repo to give Claude Code a structured way to work.

Two things, really:

1. **An agent harness** — specialized subagents (scout, builder, reviewers), hooks that mechanically enforce rules, and skills that encode step-by-step workflows.
2. **A spec-driven development process** — templates and skills that walk you from brainstorm to requirements to design to implementation to evaluation, with artifacts at each step.

## Why this exists

The goal is simple: **spend almost all of your time writing specs, and let agents turn them into pull requests without you in the loop.**

AI coding agents are powerful but undisciplined. They don't remember your architecture decisions. They don't enforce layer boundaries. They generate `except: pass` and move on. They'll happily import your DAO layer directly from a route handler if you don't stop them. And if you hand them a vague task, they'll make architectural decisions you didn't authorize and produce code that works but doesn't belong in your codebase.

The bottleneck isn't writing code — it's specifying what to build clearly enough that an agent can execute without judgment calls. Most developers skip this step because specifying feels slower than just building. But if the spec is good enough, the agent can take it from `tasks.md` to a finished PR autonomously — no babysitting, no back-and-forth, no "actually, I meant the other thing."

conductor-flow is built around this insight. It's not a coding factory or a loop-based agent orchestrator (yet — [Conductor](https://conductor.melty.sh) is powerful enough to start). It's the structured spec layer that makes autonomous execution possible: a process for turning ideas into unambiguous, agent-executable specs, plus the harness (agents, hooks, convention docs) that keeps execution on the rails.

You can write all of this into your CLAUDE.md file. But CLAUDE.md is a flat list of instructions that the agent reads once and gradually loses track of as context fills up. conductor-flow separates concerns into discrete, purpose-built components that activate at the right time.

## What's in the kit

### The spec pipeline: where you spend your time

This is the core of conductor-flow. Seven skills form a chain that turns a vague idea into a set of agent-executable task specs:

```
/new-issue → /brainstorm → /synthesize → /review-requirements
  → /design → /review-design → /tasks
```

Each step produces a markdown artifact in `specs/{branch-name}/` that gates the next step. The branch name *is* the spec folder name — no lookup needed.

**`/new-issue`** creates a git branch and matching spec folder. It auto-detects whether you need a full spec (`add-oauth-login` → brainstorm, requirements, design, tasks) or a light spec (`fix-login-timeout` → just deviations and session logs). Full specs get the complete template structure; light specs skip the ceremony.

**`/brainstorm`** is the most interactive step — and the one where your input matters most. It runs three phases:

1. **Discussion** — pure conversation, no tools. The agent asks questions, challenges assumptions, plays devil's advocate. Every significant exchange gets saved as a typed chunk (IDEA, QUESTION, CONSTRAINT) in `brainstorm/chunks/`. This phase forces you to think through the problem before anyone writes code.
2. **Exploration** — tools unlock. The agent (via scout subagents) investigates the codebase based on what you discussed. Findings get saved as RESEARCH and INSIGHT chunks. Assumptions from the discussion phase get validated against actual code.
3. **Evaluation** — a checklist walkthrough. Problem understood? Scope defined? Edge cases considered? Integration points identified? Gaps get filled with additional chunks.

**`/synthesize`** converts the brainstorm chunks into a structured `requirements.md` — problem statement, user stories, acceptance criteria, constraints, open questions. It maps chunk types to requirements sections (QUESTION + CONSTRAINT chunks → problem statement, IDEA chunks → user stories, DECISION chunks → acceptance criteria).

**`/review-requirements`** walks you through section by section, asks for confirmation on each, records adjustments as DECISION chunks, and gates on explicit approval. Requirements don't advance to design until you say "approved."

**`/design`** dispatches three scout subagents in parallel — architecture scout, related code scout, integration scout — to research the codebase before designing anything. It then produces a `design.md` covering technical approach, architecture decisions (with alternatives considered and rationale), data model, API design, error handling, security considerations, and build dependencies. Every decision requires a "why."

**`/review-design`** is the same interactive walkthrough as review-requirements, but for the design doc.

**`/tasks`** decomposes the approved design into agent-sized work items. This is the critical translation step — each task must be completable by a single builder agent within 60% of its context window. A task gets split when it spans multiple types of work (schema change + API endpoint + frontend), requires reading too many existing files to understand context, or has multiple distinct deliverables. Each task specifies which implementation skill to use (`/tdd`, `/api-route`, `/dao`, etc.), lists files to change, defines acceptance criteria, and declares dependencies on other tasks. Tasks get organized into parallelizable phases with a build order.

The output is a `tasks.md` where every acceptance criterion from requirements maps to a specific task, and every task maps to a specific skill. Hand a task to a builder agent and it has everything it needs — what to build, how to build it, what patterns to follow, how to verify it's done.

### Implementation skills (25 total)

Beyond the spec pipeline, skills encode domain-specific workflows as slash commands:

- `/tdd` — red-green-refactor with ZOMBIES test planning
- `/api-route` — scaffold route handler, request/response models, auth, validation, tests
- `/dao` — database queries, transactions, atomicity patterns
- `/db-migration` — forward-only schema changes with backfills
- `/frontend` — React components, hooks, state management
- `/dev-script` — bash/Python utility scripts
- `/mcp-server`, `/mcp-tool` — FastMCP server and tool scaffolding
- `/eval` — post-implementation validation with parallel reviewer dispatch
- `/save-history`, `/learnings` — session management and pattern capture

Each skill reads relevant convention docs from `agent_docs/` before starting, so the agent works within your project's established patterns.

### Agents (8 specialized subagents)

Agent definitions in `.claude/agents/` — each with a declared role, model, and constrained toolset:

- **Scout** — fast, read-only codebase explorer, can't edit files, keeps main context clean
- **Researcher** — deep analysis agent, evaluates libraries, reads external docs, compares approaches, produces actionable recommendations with trade-offs
- **Builder** — focused implementer, one task at a time
- **Pre-commit reviewer** — checks diffs before commit
- **4 specialized reviewers** — logic (spec compliance), quality (DRY, naming), security (OWASP), performance (N+1, leaks) — run in parallel during `/eval`

These are just markdown files. You can read exactly what each agent is instructed to do, modify them, or write your own.

### Hooks (7 mechanical quality gates)

This is the part that actually enforces things, not just suggests them. Python scripts in `.claude/hooks/` that run on every `Edit` or `Write` tool call:

- **`auto_format.py`** — runs ruff/prettier and catches error-swallowing patterns (`except: pass`, empty catch blocks, `return {}` in error handlers)
- **`check_layer_deps.py`** — enforces architecture boundaries configured in `layer_rules.json` (e.g., routes can't import DAOs)
- **`check_sql_safety.py`** — blocks string interpolation in SQL queries
- **`file_protection.py`** — prevents edits to protected files
- **`check_verbose_comments.py`** — catches over-commenting

Hooks exit with code 2 to block the action. The agent gets the error message and self-corrects. This is mechanical enforcement — it doesn't matter if the agent "forgot" your convention.

### Convention docs (13 reference documents)

`agent_docs/` contains reference docs with a dual-layer structure:

- **"This Project"** sections — blank, you fill them with your specifics (or run `/fill-docs` to auto-populate)
- **"Playbook"** sections — ship pre-filled with opinionated patterns for architecture, auth, error handling, testing, security, etc.

Covers: architecture, API conventions, auth, backend patterns, connectors, async jobs, database conventions, error handling, observability, security, testing, code quality, deployments.

### Spec templates & learnings

- `specs/_templates/` — structured templates for requirements, design docs, task breakdowns, deviation logs, eval reports
- `learnings/` — a capture-promote-apply system where session learnings get extracted, recurring patterns get promoted (with approval), and promoted patterns become part of the project's institutional memory

## What it's not

- Not a coding factory or autonomous loop — it doesn't spin up agents and fire-and-forget. You write the specs, agents execute the tasks. Conductor is the runtime that can start to close that loop.
- Not a SaaS product — it's files in your repo
- Not a wrapper around Claude — it uses Claude Code's native extensibility (skills, agents, hooks, rules)
- Not opinionated about your stack — works with Python, TypeScript, Go, whatever
- Not required to use end-to-end — pick the pieces that help, ignore the rest

## Where this is going

Right now, conductor-flow is the spec layer — the part that turns ideas into unambiguous task specs and keeps execution honest. The human is still in the loop at review gates (requirements, design) and at the end (evaluating PRs).

The vision is to shrink that loop. With [Conductor](https://conductor.melty.sh) as the workspace runtime, the path forward is: write a spec, hand it to a Conductor workspace, get back a PR. Not a ralph loop, not a coding factory — but a structured enough process that autonomous execution becomes reliable rather than reckless.

conductor-flow is the foundation for that. The specs are the interface contract between you and your agents.

## Install

```bash
git clone https://github.com/daviscohen/conductor-flow.git /tmp/conductor-flow
/tmp/conductor-flow/install.sh /path/to/your/project
```

Then: copy `CLAUDE.md.template` to `CLAUDE.md`, fill in your project details, and optionally run `/fill-docs` to auto-populate convention docs from your codebase.

Works standalone or with [Conductor](https://conductor.melty.sh) workspaces. MIT licensed.

[GitHub: daviscohen/conductor-flow](https://github.com/daviscohen/conductor-flow)
