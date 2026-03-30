# Agent Docs Index

Routing table — which doc to read based on what you're doing.

| Doc | When to Read |
|-----|--------------|
| architecture.md | Starting new work, understanding system layout, file structure |
| api-conventions.md | Creating or modifying API endpoints, response format |
| auth.md | Authentication, authorization, tokens, passwords, route protection |
| backend-patterns.md | Service layer, managers, DAOs, layer boundaries |
| connectors.md | Integrating external APIs, retry/circuit-breaker patterns |
| async-jobs.md | Background jobs, scheduled tasks, webhooks, idempotency |
| db-conventions.md | Writing queries, migrations, schema changes, connection pooling |
| error-handling.md | Handling errors, exception hierarchy, error responses |
| observability.md | Logging, request tracing, Sentry, health checks, usage tracking |
| security.md | Input validation, CORS, headers, secrets, SQL injection, SSRF |
| testing.md | Writing or debugging tests |
| code-quality.md | Before writing any code — style, naming, structure |
| deployments.md | CI/CD pipeline, containers, deploy process, rollbacks |

> **Note:** This file is referenced by skills and rules. Update it when you add or rename docs.
>
> Every doc has two sections: **This Project** (project-specific config) and **Playbook** (opinionated patterns). The `/fill-docs` skill fills the "This Project" sections by exploring your codebase.
