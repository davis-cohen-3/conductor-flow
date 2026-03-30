# Connectors

> External service integration — API wrappers, retry, circuit breaking, rate limiting, timeouts.

## This Project

| Service | Connector | Base URL | Rate Limit | Timeout |
|---------|-----------|----------|------------|---------|
| {Apollo} | {ApolloConnector} | {api.apollo.io} | {100/min} | {10s connect, 30s read} |
| {Gmail} | {GmailConnector} | {googleapis.com} | {250/day} | {5s connect, 10s read} |

| Setting | Value |
|---------|-------|
| Connector base path | {src/connectors/} |
| HTTP client | {httpx.AsyncClient} |
| Credential storage | {environment variables} |

---

## Playbook

### Wrapper Pattern

Wrap every third-party API in a connector class. Connectors are called by managers, never by DAOs or routes. Each connector handles:
- Authentication and credential management
- Rate limiting
- Retry with backoff
- Circuit breaking
- Error translation (SDK exceptions → domain exceptions)

```python
class PaymentConnector:
    def __init__(self):
        self._rate_limiter = RateLimiter(max_requests=100, period=60)
        self._consecutive_failures = 0
        self._circuit_open_until = None

    async def charge(self, amount: int, customer_id: str) -> PaymentResult:
        return await self._request_with_retry(
            "POST", "/charges", json={"amount": amount, "customer": customer_id}
        )
```

### Retry with Exponential Backoff

```python
async def _request_with_retry(self, method: str, endpoint: str, retries: int = 2, **kwargs):
    if self._circuit_open_until and time.time() < self._circuit_open_until:
        raise SystemOperationException("Service temporarily unavailable (circuit open)")

    for attempt in range(retries + 1):
        try:
            result = await self._rate_limited_request(method, endpoint, **kwargs)
            self._consecutive_failures = 0
            return result
        except SystemOperationException as e:
            if "rate limit" in str(e).lower() or "invalid" in str(e).lower():
                raise  # Don't retry client errors

            self._consecutive_failures += 1
            if self._consecutive_failures >= 5:
                self._circuit_open_until = time.time() + 60

            if attempt < retries:
                await asyncio.sleep(2 ** attempt)  # 1s, 2s, 4s...
                continue
            raise
```

**Rules:**
- Retry 5xx and timeouts. Never retry 4xx (client errors).
- Exponential backoff: `2^attempt` seconds. Add jitter for high-concurrency.
- Cap at 2-3 retries.
- Retry at **one layer only** — the connector retries, the manager does not.

### Circuit Breaker

```
Closed (normal) → 5 consecutive failures → Open (fail-fast)
                                                │
                                        60s cooldown expires
                                                │
                                            Half-Open → success → Closed
                                                     → failure → Open
```

Log when circuits open — it signals a systemic issue.

### Rate Limiting

```python
# Per-user: prevent one user from exhausting shared quota
user_limiter = RateLimiter(max_requests=20, period=60)

# Platform-wide: stay within API provider's limits
platform_limiter = RateLimiter(max_requests=500, period=60)
```

Pre-check quotas before expensive operations:

```python
async def generate(self, prompt: str, user_id: str):
    if not await usage_tracker.check_quota(user_id):
        raise RateLimitException("Daily budget exceeded")
    result = await llm_connector.complete(prompt)
    await usage_tracker.track_usage("completion", result.token_count, user_id)
    return result
```

### Timeout Policies

| Connection type | Connect timeout | Read timeout |
|----------------|----------------|-------------|
| Fast APIs (auth, lookup) | 5s | 10s |
| Slow operations (enrichment, generation) | 10s | 180s |
| Webhooks (outbound) | 5s | 30s |

Always set **both** connect and read timeouts. A missing timeout is a resource leak waiting to happen.

### Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Retry at multiple layers (connector + manager + route) | Retry at one layer only (connector) |
| Missing timeouts on HTTP clients | Always set connect + read timeouts |
| Call connectors from DAOs | DAOs only touch the database — managers call connectors |
| Retry 4xx client errors | Only retry 5xx and timeouts |
| Ignore circuit breaker state | Fail fast when circuit is open |
