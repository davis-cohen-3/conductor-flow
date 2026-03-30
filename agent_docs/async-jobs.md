# Async Jobs

> Background scheduling, task queues, idempotency, and webhook handling.

## This Project

| Setting | Value |
|---------|-------|
| Scheduler | {APScheduler} |
| Task queue | {none / Celery / ARQ} |
| Scaling model | {single instance} |

### Scheduled Jobs

| Job ID | Schedule | Function | Description |
|--------|----------|----------|-------------|
| {process_pending_emails} | {every 3h} | {run_email_processing} | {Process queued emails} |
| {cleanup_expired_tokens} | {every 30m} | {run_token_cleanup} | {Remove expired tokens} |

### Webhook Endpoints

| Provider | Path | Signature Header |
|----------|------|-----------------|
| {Stripe} | {/webhooks/stripe} | {Stripe-Signature} |

---

## Playbook

### When to Go Async

Push work out of the request cycle when:
- Operation takes **>500ms** (external API calls, batch processing)
- Result isn't needed for the response (notifications, analytics, cleanup)
- Work can be retried independently (email sends, webhook deliveries)

Keep synchronous when the response depends on the result, failure should fail the request, or the operation is fast (<100ms).

### APScheduler Patterns

For cron-like recurring tasks in a monolith that doesn't need distributed execution:

```python
from apscheduler.triggers.cron import CronTrigger

jobs = [
    {
        "id": "process_pending_emails",
        "func": run_email_processing,
        "trigger": CronTrigger(hour="*/3", minute=0),
    },
    {
        "id": "cleanup_expired_tokens",
        "func": run_token_cleanup,
        "trigger": CronTrigger(minute=30),
    },
]
```

**When to graduate to a distributed queue** (Celery, ARQ, Dramatiq):
- Multiple workers needed for parallelism
- Jobs must survive process restarts
- Need retry/dead-letter infrastructure

### Task Implementation

Background tasks are plain async functions that call managers directly:

```python
async def run_email_processing() -> dict:
    app_logger.info("Starting email processing run")
    stats = await email_manager.process_pending()
    app_logger.info(f"Email processing complete: {stats}")
    return stats
```

- Log start and completion with stats
- Catch and log exceptions — don't crash the scheduler
- One task, one job — keep focused
- Reuse manager logic — tasks orchestrate, don't duplicate

### Idempotency Strategies

Make every background job safe to run twice:

| Strategy | How |
|----------|-----|
| Database upserts | `ON CONFLICT` — simplest, handles most cases |
| Idempotency keys | Client-provided UUID stored with TTL |
| External event IDs | Store webhook/event IDs, skip duplicates |
| Set operations | `SET balance = $1` not `SET balance = balance + $1` |

### Webhook Handling

```python
@router.post("/webhooks/provider")
async def provider_webhook(request: Request):
    payload = await request.body()
    signature = request.headers.get("X-Signature")
    if not hmac.compare_digest(compute_signature(payload), signature):
        raise AuthenticationException("Invalid signature")

    event = parse_event(payload)
    await process_event(event)
    return {"status": "received"}
```

- Always verify signatures with `hmac.compare_digest` (constant-time)
- Return 200/202 quickly — providers retry on timeout
- Process idempotently — providers send duplicates
- For heavy processing: store event, return 202, process via background job

### Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Bare `except: pass` in background jobs | Catch, log with trace, continue |
| `print()` in tasks | Use `app_logger` — gets request context |
| Accumulating operations (`balance += amount`) | Idempotent operations (`balance = amount`) |
| Verify webhook signatures with `==` | Use `hmac.compare_digest` (constant-time) |
| Process heavy webhook work inline | Store event, return 202, process async |
