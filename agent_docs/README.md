# Agent Documentation

Convention documents that Claude reads before working in specific areas of the codebase. Each doc combines **project-specific config** with **opinionated playbook patterns**.

## How It Works

1. Skills reference `agent_docs/index.md` to find relevant docs
2. The routing table in `index.md` maps topics to documents
3. Claude reads the relevant docs before writing code

## Document Structure

Every doc has two sections:

### This Project (top)
Project-specific configuration — what technologies you use, where files live, what conventions you've chosen. Pre-filled with Python/FastAPI/PostgreSQL defaults. Customize per project.

### Playbook (bottom)
Researched, opinionated patterns for building Python backend services. Ships pre-filled. Stable across projects — adjust only when your approach differs.

## Getting Started

1. Run `/fill-docs` to auto-populate "This Project" sections by exploring your codebase
2. Review and adjust the pre-filled defaults
3. The playbook sections work out of the box — modify only where your patterns differ

## Docs Available

| Doc | Scope |
|-----|-------|
| `architecture.md` | System layout, layers, file structure |
| `api-conventions.md` | REST patterns, response format, route organization |
| `auth.md` | Authentication, authorization, tokens, passwords |
| `backend-patterns.md` | Managers, DAOs, layer boundaries, data flow |
| `connectors.md` | External API wrappers, retry, circuit breaker |
| `async-jobs.md` | Background jobs, scheduling, webhooks, idempotency |
| `db-conventions.md` | Schema patterns, query style, migrations, connections |
| `error-handling.md` | Exception hierarchy, error responses, logging vs. returning |
| `observability.md` | Logging, request tracing, Sentry, health checks |
| `security.md` | Input validation, CORS, headers, secrets, injection prevention |
| `testing.md` | Test runner, fixtures, naming, coverage |
| `code-quality.md` | Style, naming, structure, async patterns |
| `deployments.md` | CI/CD, containers, migrations, rollbacks |
