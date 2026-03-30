---
name: api-route
description: Use when adding new API endpoints or modifying existing ones. Scaffolds the route handler, request/response models, and wires up to the service layer with tests. Python/FastAPI focused.
---

# API Route

STARTER_CHARACTER = 🛣️

When starting, announce: "🛣️ Using API-ROUTE skill — Scaffolding new route"

## Pre-check

1. Read `agent_docs/index.md` for routing table
2. Read `agent_docs/api-conventions.md` (or equivalent) — if it doesn't exist, ask the user about:
   - Response format / response handler
   - Exception handler decorator
   - Auth middleware / dependency injection
   - Route organization (router prefixes, mount points)
   - Pagination pattern (offset or cursor-based)
3. **Read 2-3 existing route files** to see the patterns in practice — match them exactly

If no agent_docs exist, proceed with best practices and document decisions for the user.

## Core Principles

### Routes Are Thin

Routes do exactly four things: validate input, authenticate, delegate, respond.

```python
@router.post("/items", response_model=ItemResponse)
@handle_exceptions  # project's exception handler decorator
async def create_item(
    body: CreateItemRequest,           # 1. Validated by Pydantic
    user: User = Depends(get_current_user),  # 2. Auth via dependency injection
) -> ItemResponse:
    item = await item_service.create(user, body)  # 3. Delegate (one call)
    return ItemResponse(data=item)     # 4. Return response
```

### Auth Lives in Middleware

- Identity (who is this user?) is resolved via `Depends()` / middleware
- The route receives the authenticated user — it does NOT parse tokens or check headers
- Ownership (does this user own this resource?) is verified in the manager/service layer

### Exception Handling via Decorators

- Routes use the project's exception handler decorator
- Business logic throws domain exceptions — the decorator maps them to HTTP responses
- Routes do NOT catch exceptions or build error responses manually

### Routes Never Call DAOs or Connectors

```
✅  Route → Manager/Service → DAO/Connector
❌  Route → DAO
❌  Route → External API client
```

## Resource Design

- URLs use **plural nouns** in kebab-case: `/api/v1/team-members`
- Standard CRUD maps to HTTP methods:
  - `GET /items` — list (with pagination)
  - `GET /items/{id}` — get one
  - `POST /items` — create
  - `PUT /items/{id}` — full update
  - `PATCH /items/{id}` — partial update
  - `DELETE /items/{id}` — delete
- Non-CRUD actions use verbs as POST: `POST /items/{id}/archive`
- Nested resources for clear ownership: `/users/{user_id}/settings`

## Request/Response Patterns

### Request Validation

Use Pydantic models for all request bodies. Validate at the boundary:

```python
class CreateItemRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    category: ItemCategory  # Enum validates automatically
```

### Response Envelope

Match the project's response format. If none exists, use:

```python
# Single item
{"data": { ... }}

# Collection with pagination
{"data": [ ... ], "pagination": {"total": 100, "offset": 0, "limit": 20}}

# Error
{"error": {"code": "NOT_FOUND", "message": "Item not found"}}
```

### Pagination

Check which pattern the project uses. Two options:
- **Offset-based** (simpler, fine for admin UIs): `?offset=0&limit=20`
- **Cursor-based** (better for large datasets, infinite scroll): `?cursor=abc123&limit=20`

## Process

### Step 1: Define the Route

From spec or user description:
- HTTP method and path
- Purpose
- Request body / query params
- Response shape
- Auth requirements (public, authenticated, specific roles)

### Step 2: Match Existing Patterns

Read existing route files and identify:
- Router prefix and mount point (check where routers are registered)
- Exception handler decorator name
- Auth dependency injection function
- Response handler / response format
- Request/response model patterns

### Step 3: Scaffold with Tests

1. **Route test** — verify status codes, response shape, auth enforcement
2. **Route implementation** — thin handler matching existing patterns
3. **Manager/service test** — verify business logic, edge cases, error handling
4. **Manager/service implementation** — where the real work happens

Use `/tdd` for complex business logic in the service layer. For simple CRUD routes, write the route and tests directly.

## Rules

- Routes contain NO business logic
- Routes NEVER access DAOs or connectors directly — must go through managers/services
- Always use the project's exception handler decorator
- Always use the project's response handler for consistent response format
- Always verify the router mount point before adding routes
- Match the async/sync convention of existing routes
- Always validate input via Pydantic models, never manual parsing

## Checklist

Before marking complete:
- [ ] Route matches existing patterns in codebase
- [ ] Auth injected via dependency, not handled in route
- [ ] Exception handler decorator applied
- [ ] Route delegates to manager/service (no direct DAO/connector calls)
- [ ] Request validated via Pydantic model
- [ ] Response uses project's response format
- [ ] Pagination included for list endpoints
- [ ] Tests cover success, auth failure, validation error, and not-found cases
- [ ] Tests pass
