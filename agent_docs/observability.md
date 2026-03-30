# Observability

> Logging, error tracking, and monitoring conventions. Cloud-native, stdout-first.

## This Project

| Setting | Value |
|---------|-------|
| Logger module | {src.infra.logging} |
| Log prefix | {APP} |
| Sentry DSN env var | {SENTRY_DSN} |
| Request ID header | {X-Request-ID} |
| Health check path | {/health} |
| Log level env var | {LOG_LEVEL} |
| Domain loggers | {app_logger, prompt_logger} |

---

## Playbook

### Architecture

```
Request arrives
  │
  ├── RequestIDMiddleware    → Generate UUID, set contextvars, add X-Request-ID header
  ├── AuthMiddleware         → Set user context in contextvars
  ├── RequestLoggingMiddleware → Log method, path, status, duration
  │
  ▼
  Route handler / Service / DAO
  │
  ├── app_logger.info(...)   → Auto-injects request ID + user ID via formatter
  ├── raise AppException     → Exception handler logs + returns safe response
  └── Sentry capture         → Production only, tagged with request ID + user context
```

## Custom Logger

### Setup

Build a thin wrapper around Python's `logging` module. No third-party logging libraries.

```python
import logging
from contextvars import ContextVar

_current_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)

class UserContextFormatter(logging.Formatter):
    """Injects request ID and user ID into every log line automatically."""

    def format(self, record):
        request_id = _current_request_id.get()
        user_id = get_current_user_id()

        # Truncate IDs for readability (first 8 chars of request, last 8 of user)
        req_short = request_id[:8] if request_id else "--------"
        uid_short = user_id[-8:] if user_id else "--------"

        record.user_context = f"req:{req_short} uid:{uid_short}"
        return super().format(record)

def setup_logger(name: str, log_prefix: str) -> logging.Logger:
    logger = logging.getLogger(name)
    logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))

    handler = logging.StreamHandler(sys.stdout)  # stdout only — cloud captures it
    formatter = UserContextFormatter(
        fmt=f"[{log_prefix}] %(user_context)s %(levelname)s: %(message)s"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    return logger

# Module-level singletons
app_logger = setup_logger("application", "APP")
prompt_logger = setup_logger("prompts", "PROMPT")
```

### Import Pattern

Every file that logs uses the same import:

```python
from myapp.infra.logging import app_logger
```

Never create new logger instances. Always use the shared `app_logger` (or a domain-specific logger like `prompt_logger` for LLM interactions).

### Output Format

```
[APP] req:a1b2c3d4 uid:45678901 INFO: [HTTP] GET /api/users/profile - 200 - 125.3ms
[APP] req:a1b2c3d4 uid:45678901 INFO: APOLLO: record_contact used 1 units (user=01HR..., resource=contact:abc123)
[APP] req:-------- uid:-------- INFO: Server started on port 8000
```

## Log Levels

| Level | When to Use | Examples |
|-------|-------------|---------|
| **DEBUG** | Internal flow details, cache hits/misses, token validation steps | JWT decode success, rate limit token bucket status |
| **INFO** | User actions, major operations, request/response logs, usage tracking | Login success, OAuth connected, DB initialized, HTTP request log |
| **WARNING** | Recoverable failures, degraded operations, validation issues | Failed file cleanup, token refresh failure, external API auth error |
| **ERROR** | Unrecoverable failures, system errors, data integrity issues | DB connection failure, unhandled exception, critical auth failure |

**Rules:**
- Default level is `INFO`. Set via `LOG_LEVEL` env var.
- **Never log at ERROR for expected client mistakes** (bad input, 404s). Those are INFO or WARNING.
- **Never log sensitive data** — no passwords, tokens, API keys, PII beyond user ID/email.
- **Always include context** — what operation failed, which user/resource, what the impact is.

## Message Prefixes

Use bracketed prefixes to make logs greppable:

| Prefix | Domain |
|--------|--------|
| `[HTTP]` | Request/response logging |
| `[AUTH]` | Authentication events |
| `[MCP]` | MCP tool calls |
| `[DB]` | Database operations |
| Service name in caps | Usage tracking (`APOLLO:`, `GMAIL:`, `LLM:`) |

```python
app_logger.info("[HTTP] GET /api/users - 200 - 125.3ms")
app_logger.info("[AUTH] Login attempt - email: user@example.com")
app_logger.warning("[DB] Slow query detected - 2.3s - get_user_contacts")
```

## Request ID Correlation

### Middleware

Generate a UUID per request, store in contextvars, return in response header:

```python
class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        request_id = str(uuid.uuid4())
        set_request_id(request_id)
        response = await call_next(request)
        response.headers["X-Request-ID"] = request_id
        return response
```

### Why This Matters

Every log line from a single request shares the same `req:XXXXXXXX` prefix. To trace a request end-to-end:

```bash
# Find all logs for a specific request
grep "req:a1b2c3d4" logs.txt

# Or in Cloud Logging
jsonPayload.message =~ "req:a1b2c3d4"
```

The `X-Request-ID` response header lets the client report issues with a correlation ID.

## Request Logging

Log every HTTP request with method, path, status code, and duration:

```python
class RequestLoggingMiddleware(BaseHTTPMiddleware):
    SKIP_PATHS = {"/health", "/metrics"}

    async def dispatch(self, request, call_next):
        if request.url.path in self.SKIP_PATHS:
            return await call_next(request)

        start = time.time()
        response = await call_next(request)
        duration_ms = (time.time() - start) * 1000

        app_logger.info(
            f"[HTTP] {request.method} {request.url.path} - {response.status_code} - {duration_ms:.1f}ms"
        )
        return response
```

**Skip health checks** — they fire constantly and add noise.

> For exception logging helpers and "what to log vs. what to return" patterns, see `error-handling.md`.

## Sentry Integration

### Setup

Production-only. Gracefully no-op in development:

```python
def init_sentry() -> bool:
    environment = os.getenv("ENVIRONMENT", "development")
    dsn = os.getenv("SENTRY_DSN")

    if environment != "production" or not dsn:
        return False  # All capture functions become no-ops

    sentry_sdk.init(
        dsn=dsn,
        environment=environment,
        release=os.getenv("SENTRY_RELEASE") or os.getenv("GIT_SHA"),
        traces_sample_rate=0.2,  # 20% of transactions
        before_send=_before_send,
    )
    return True
```

### What Gets Captured

| Capture | Don't Capture |
|---------|---------------|
| Unhandled exceptions | 4xx client errors |
| `SystemOperationException` | Validation errors |
| `DataIntegrityException` | Auth failures (expected) |
| Performance traces (20% sampled) | Health check transactions |

### Enriching Events

Always tag Sentry events with request context:

```python
def _before_send(event, hint):
    request_id = get_request_id()
    if request_id:
        event["tags"]["request_id"] = request_id
    return event

# When capturing explicitly:
def capture_exception_with_context(exc, *, function_name=None, path=None, extra=None):
    sentry_sdk.set_tag("function_name", function_name)
    sentry_sdk.set_tag("path", path)
    if extra:
        for key, value in extra.items():
            sentry_sdk.set_extra(key, value)
    sentry_sdk.capture_exception(exc)
```

## Health Checks

Expose a `/health` endpoint that checks downstream dependencies:

```python
@app.get("/health")
async def health():
    db_status = "healthy"
    try:
        async with acquire_connection() as conn:
            await conn.fetchval("SELECT 1")
    except Exception as e:
        app_logger.error(f"Database health check failed: {e}")
        db_status = "unhealthy"

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "version": "2.0.0",
        "service": "my-service",
        "database": db_status,
        "environment": os.getenv("ENVIRONMENT", "development"),
    }
```

**Rules:**
- Always check the database. Add checks for Redis, external APIs, etc. as needed.
- Return `"degraded"` not `"unhealthy"` if the service can partially function.
- Exempt from request logging and auth middleware.
- Keep it fast — health checks run frequently.

## Usage Tracking

For services with metered resources (API credits, email sends, token budgets), log usage at INFO level alongside DB tracking:

```python
app_logger.info(
    f"APOLLO: {operation_type} used {units_used} units "
    f"(user={user_id}, resource={resource_type}:{resource_id})"
)
```

This creates a human-readable audit trail in logs that complements the database records.

## Cloud-Native Logging

### stdout Only

**Do not use file handlers in production.** Cloud platforms (GCP Cloud Run, Docker, K8s) capture stdout automatically.

```python
# Correct — stdout handler
handler = logging.StreamHandler(sys.stdout)

# Wrong — file handler in production
handler = logging.FileHandler("/var/log/app.log")  # Don't do this
```

File handlers are acceptable for local dev scripts or standalone services (e.g., a scraper) where cloud log capture isn't available. Use `RotatingFileHandler` with `maxBytes=10MB, backupCount=3` if you must.

> For full environment-based config matrix, see `deployments.md`.

## Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Create new logger instances per file | Import shared `app_logger` singleton |
| Log at ERROR for client input mistakes | Use INFO or WARNING — ERROR means something is broken |
| Include passwords/tokens/PII in logs | Log user IDs and emails only |
| Use `print()` for debugging | Use `app_logger.debug()` — it gets the context injection |
| Log without context (bare "Error occurred") | Include what, who, and impact: `"[DB] User update failed for {user_id}: {error}"` |
| Add file handlers in production | stdout only — let the platform handle capture |
| Capture expected errors in Sentry | Only capture genuine system failures |
| Skip request ID propagation | Always set request ID in middleware, always include in Sentry tags |
