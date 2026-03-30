# Deployments

> How code gets from a branch to production. Covers CI/CD, containers, migrations, health checks, rollbacks, and post-deploy verification.

## This Project

| Setting | Value |
|---------|-------|
| Cloud provider | {GCP} |
| Project ID | {project-id} |
| Region | {us-central1} |
| Compute | {Cloud Run} |
| Database | {Cloud SQL PostgreSQL} |
| Container registry | {Artifact Registry} |
| CI/CD | {GitHub Actions / Cloud Build} |
| Monitoring | {Cloud Logging + Sentry} |

### Services

| Service | GCP Product | Name | Purpose |
|---------|-------------|------|---------|
| {Backend API} | {Cloud Run} | {service-name} | {FastAPI application} |
| {Database} | {Cloud SQL} | {instance-name} | {PostgreSQL} |

### Access Commands

```bash
# Cloud Run logs
gcloud run services logs read {service-name} --limit=100 --region={region}

# Cloud SQL connect
cloud-sql-proxy {project-id}:{region}:{instance-name} &
psql -h 127.0.0.1 -U {username} -d {database}
```

### Environment Config

| Behavior | Development | Production |
|----------|-------------|------------|
| Log level | DEBUG | INFO |
| Sentry | Disabled | Enabled |
| Secure cookies | `secure=False` | `secure=True` |
| DB SSL | Off | On (TLS) |
| DB pool size | 2-10 | 1-5 (per instance) |
| CORS origins | localhost:3000, 5173 | Production domains |

---

## Playbook

### Pipeline Overview

```
Push to main
  │
  ├── CI: Lint + Security Scan + Tests
  │     ├── Ruff / ESLint (style + security rules)
  │     ├── Bandit / Semgrep (vulnerability scan)
  │     ├── Custom linters (SQL injection, DAO usage)
  │     └── Test suite (unit + integration)
  │
  ├── Build: Docker image
  │     ├── Multi-stage build (frontend assets + backend runtime)
  │     ├── Tag with commit SHA
  │     └── Push to container registry
  │
  └── Deploy: Roll out new revision
        ├── Run database migrations
        ├── Start new containers
        ├── Health check passes → serve traffic
        └── Health check fails → stop rollout
```

## Containerization

### Multi-Stage Build

Separate build-time dependencies from the runtime image:

```dockerfile
# Stage 1: Build frontend assets
FROM node:20-slim AS frontend-builder
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

# Stage 2: Python runtime
FROM python:3.12-slim

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ ./src/
COPY --from=frontend-builder /app/frontend/build ./frontend/build

# Non-root user
RUN useradd --create-home appuser
USER appuser

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:8080/health', timeout=5)" || exit 1

ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["python", "src/myapp/main.py"]
```

**Rules:**
- Always run as non-root user
- Use `--no-cache-dir` for pip to keep image small
- Set `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1`
- Tag images with commit SHA, not `latest`

## Database Migrations

### Entrypoint Safety

The container entrypoint validates the database is ready before starting:

```bash
#!/bin/bash
set -e

# 1. Wait for database
echo "Waiting for PostgreSQL..."
for i in $(seq 1 60); do
    pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" && break
    sleep 1
done

# 2. Verify database exists (never create from scratch in production)
if ! psql -h "$DB_HOST" -U "$DB_USER" -lqt | grep -qw "$DB_NAME"; then
    echo "ERROR: Database $DB_NAME does not exist. Refusing to start."
    exit 1
fi

# 3. Run migrations
python scripts/run_migrations.py

# 4. Start application
exec "$@"
```

### Migration Runner

- Migrations run **before** the app starts, inside the entrypoint
- Each migration is wrapped in a transaction — failure rolls back automatically
- Version tracking in a `schema_migrations` table (version, description, applied_at, status)
- Naming convention: `v2.5.0_to_v2.6.0_description.sql`
- **Forward-only** — never write rollback migrations. Fix forward instead.

### Migration Safety

- Never hold a transaction open during data backfill on a large table — batch it
- Never rename/drop columns in the same deploy that stops using them. Two-step: stop using → deploy → remove
- Always test migrations against a copy of production data before deploying

### Health Checks

> For health check endpoint implementation, see `observability.md`. Key deployment concern: exempt `/health` from auth, logging, and rate limiting. Configure probe intervals at 30s.

### Secret Injection

> For secret storage rules and rotation policies, see `security.md`. Deployment-specific: inject secrets as environment variables at deploy time, never bake into the image. Use `:latest` version reference so rotation doesn't require redeploy.

### Connection Pool Sizing

Cloud Run (and similar serverless) scales instances up/down. Each instance gets its own connection pool, so keep per-instance pools small:

```python
DB_POOL_MIN_SIZE = 1    # Don't hold idle connections
DB_POOL_MAX_SIZE = 5    # Cloud Run: many instances × small pool
DB_COMMAND_TIMEOUT = 60  # Kill runaway queries
```

Traditional servers (always-on) can use larger pools (10-20).

> For full environment config matrix, see the "This Project" section at the top of this file. For DB pool conventions, see `db-conventions.md`.

## Rollback

### Strategy

1. **Check**: Look at error rates, health endpoint, logs after deploy
2. **Decide**: If errors spike, roll back. Don't debug in production under pressure.
3. **Execute**: Redeploy the previous known-good image by commit SHA

```bash
# Cloud Run rollback
gcloud run deploy my-service \
  --image us-central1-docker.pkg.dev/project/repo/app:PREVIOUS_SHA \
  --region us-central1

# Or route traffic back to previous revision
gcloud run services update-traffic my-service \
  --to-revisions=PREVIOUS_REVISION=100
```

### Migration Rollback

If a migration caused the issue:
- **Don't roll back the migration.** Write a new migration that fixes the problem (fix forward).
- If the schema change is incompatible with the old code, you need to fix the migration before rolling back the app.
- This is why schema changes should be backward-compatible: the old code should still work with the new schema.

## Post-Deploy Verification

### Checklist

After every deploy:

1. **Health check** — `/health` returns `"status": "healthy"`
2. **Error rate** — check Sentry / error monitoring for new errors
3. **Logs** — scan for ERROR/WARNING in the first few minutes
4. **Critical paths** — manually or via smoke test: login, core CRUD operations
5. **Migrations** — verify `schema_migrations` shows the new version as applied

### Monitoring

Set up alerts for:
- Health endpoint returns `"degraded"` or `"unhealthy"`
- Error rate > 5% over 5 minutes
- Request latency p99 > 5 seconds
- Database connection pool exhaustion

## CI Security Pipeline

Run security tools on every push, not just deploys:

```yaml
steps:
  - run: ruff check --select S .       # Bandit rules
  - run: bandit -r src/                 # Security scan
  - run: semgrep --config .semgrep.yml  # Custom rules
  - run: pip-audit                      # Dependency vulnerabilities
  - run: python scripts/lint_sql_injection.py  # Project-specific
```

Gate deployments on all checks passing. Never skip CI for "just a small change."

## Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Tag images as `latest` | Tag with commit SHA for traceability |
| Run containers as root | Create and use a non-root user |
| Bake secrets into Docker images | Inject via environment at deploy time |
| Write rollback migrations | Fix forward with a new migration |
| Skip CI for "small changes" | Every push goes through the full pipeline |
| Drop/rename columns in the same deploy that stops using them | Two deploys: stop using → remove |
| Debug production under pressure | Roll back first, investigate after |
| Large connection pools in serverless | Small pools per instance (1-5) |
| Auto-start without DB readiness check | Wait for PostgreSQL, validate DB exists, run migrations |
