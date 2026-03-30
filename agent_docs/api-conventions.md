# API Conventions

> REST patterns, response format, route organization, and endpoint design.

## This Project

| Setting | Value |
|---------|-------|
| Framework | FastAPI |
| Validation | Pydantic v2 |
| Response envelope | `{"status": "success/error", "data": ...}` |
| Auth header | `Authorization: Bearer <token>` |
| Pagination | `limit` + `offset` query params |
| URL style | kebab-case paths, snake_case params |
| Route base path | {src/api/} |
| Versioning | {none / URL prefix /v1/ / header} |

### Route Organization

| Module | Prefix | Purpose |
|--------|--------|---------|
| {auth_routes} | {/auth} | {Login, register, token refresh} |
| {user_routes} | {/users} | {User profile, settings} |
| {admin_routes} | {/admin} | {Admin operations} |

### Status Codes

| Code | When to Use |
|------|-------------|
| 200 | Successful read or update |
| 201 | Resource created |
| 400 | Validation error (bad input) |
| 401 | Not authenticated |
| 403 | Authenticated but not authorized |
| 404 | Resource not found |
| 429 | Rate limit exceeded |
| 500 | Unexpected server error |

---

## Playbook

### Keep Routes Thin

Routes handle HTTP concerns only: extract auth context, call one manager method, return the result. **Target: 5-15 lines per route handler.**

```python
@router.post("/{item_id}/track")
@handle_exceptions
async def track_item(
    item_id: str,
    current_user: RequestContext = Depends(get_current_user),
) -> Dict[str, Any]:
    result = await tracking_manager.track(current_user.user_id, item_id)
    return {"status": "success", "data": result}
```

No business logic in routes. No try/catch — use `@handle_exceptions` decorator (see `error-handling.md`).

### Response Format

Always use the envelope. Use typed Pydantic response models to control what the client sees:

```python
class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    created_at: datetime

@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    return await user_manager.get(user_id)
```

### Pagination

Enforce bounds on all list endpoints:

```python
@router.get("/items")
async def list_items(
    limit: int = Query(default=20, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    return await item_manager.list(limit=limit, offset=offset)
```

### Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Business logic in route handlers | Move to manager — routes are thin |
| Try/catch in routes | Use `@handle_exceptions` decorator |
| Return raw DB rows | Use typed Pydantic response models |
| Unbounded list endpoints | Enforce `limit` (1-500) and `offset` |
| Mix HTTP concerns with business logic | Routes call one manager method |

> For input validation patterns, see `security.md`. For error response format, see `error-handling.md`.
