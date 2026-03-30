# Error Handling

> Exception hierarchy, error responses, and the single source of truth for "what to log vs. what to return."

## This Project

| Setting | Value |
|---------|-------|
| Base exception class | {AppException} |
| Exception module | {src/core/exceptions.py} |
| Handler decorator | {@handle_exceptions} |
| Error response format | `{"error": "message", "request_id": "..."}` |

### Exception Hierarchy

```
AppException
├── ValidationException          → 400
├── AuthenticationException      → 401
├── AuthorizationException       → 403
├── ResourceNotFoundException    → 404
├── RateLimitException           → 429
├── DataIntegrityException       → 500
└── SystemOperationException     → 500
```

---

## Playbook

### Exception Decorator

Use a single decorator on all routes for consistent error-to-HTTP mapping. No try/catch in routes — managers raise, the decorator catches:

```python
@handle_exceptions
async def get_item(id: str):
    item = await item_manager.get(id)
    return {"status": "success", "data": item}
```

The decorator maps domain exceptions to HTTP responses and logs appropriately.

### What to Log vs. What to Return

```python
# Log the full error server-side
app_logger.error(f"[DB] Failed to update user {user_id}: {e}")
log_exception_with_trace(app_logger, "User update failed", e)

# Return a safe message to the client
raise SystemOperationException("Failed to update user profile")
# → HTTP 500: {"error": "Failed to update user profile"}
```

### Exception Logging Helper

```python
def log_exception_with_trace(logger, message: str, exception: Exception, level=logging.ERROR):
    tb_str = "".join(traceback.format_exception(type(exception), exception, exception.__traceback__))
    logger.log(level, f"{message}: {str(exception)}")
    logger.log(level, f"Exception type: {type(exception).__name__}")
    logger.log(level, f"Stack trace:\n{tb_str}")
```

### What Never Appears in Responses

- Stack traces
- SQL queries or database errors
- Internal file paths
- Configuration values
- Full exception messages from libraries

Always include `request_id` in error responses for correlation.

### Auth Error Safety

Never leak user existence — use generic messages for both missing user and wrong password:

```python
# Good — generic message for both cases
if not user or not verify_password(password, user.password_hash):
    raise AuthenticationException("Invalid email or password")
```

Guard timing attacks: always run the password hash check even if the user doesn't exist (compare against a dummy hash).

### Error Handling Principles

- **Raise, don't return**: Use domain exceptions, not None or error dicts
- **Catch specific exceptions**: `except asyncpg.PostgresError`, not bare `except Exception`
- **Don't swallow exceptions**: No `except: pass` — catch, log, re-raise with context
- **Re-raise with context**: Use `raise DomainException("message") from e`
- **Fail fast**: Validate at the entry point, not three layers deep

### Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Return None for errors | Raise domain exceptions |
| `except Exception: pass` | Catch specific exceptions, log, re-raise |
| Different errors for "user not found" vs "wrong password" | Generic "Invalid credentials" for both |
| Expose stack traces in API responses | Generic error + request_id; full trace in server logs |
| Try/catch in route handlers | Use `@handle_exceptions` decorator |
| Swallow auth exceptions silently | Log server-side, return safe error to client |
| Log without context ("Error occurred") | Include what, who, and impact |
