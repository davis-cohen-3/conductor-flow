# Backend Patterns

> Service layer architecture for monolith backends. Managers, DAOs, and data flow.

## This Project

| Setting | Value |
|---------|-------|
| Framework | {FastAPI} |
| Layer structure | {routes → managers → DAOs + connectors} |
| Singleton pattern | {module-level instances} |
| Event bus | {custom / none} |
| Manager base path | {src/core/{domain}_manager.py} |
| DAO base path | {src/core/dao/} |

---

## Playbook

### Layer Architecture

```
Route (thin)          → HTTP concerns only: parse input, call manager, format response
  │
Manager / Service     → Business logic, validation, orchestration, event emission
  │
  ├── DAO             → SQL, transactions, data access
  └── Connector       → Third-party API wrappers
```

Managers coordinate between DAOs and connectors. DAOs only touch the database. Connectors only talk to external APIs. Neither DAOs nor connectors know about each other — the manager orchestrates.

## Route Handlers

### Keep Routes Thin

Routes handle HTTP concerns only: extract auth context, call one manager method, return the result. No business logic.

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

**Target: 5-15 lines per route handler.** If it's longer, logic belongs in the manager.

### Exception Decorator

Use a single decorator on all routes for consistent error-to-HTTP mapping:

```python
@handle_exceptions
async def get_item(id: str):
    item = await item_manager.get(id)
    return {"status": "success", "data": item}
```

The decorator maps domain exceptions to HTTP responses:

| Exception | HTTP Status |
|-----------|-------------|
| `ValidationException` | 400 |
| `AuthenticationException` | 401 |
| `AuthorizationException` | 403 |
| `ResourceNotFoundException` | 404 |
| `RateLimitException` | 429 |
| `SystemOperationException` | 500 |

No try/catch in routes. Managers raise, the decorator catches.

## Managers / Services

### One Manager Per Domain

Each business domain gets a manager class that owns its logic. The manager is the orchestration point — it calls DAOs for persistence and connectors for external data:

```python
class OrderManager:
    async def create(self, user_id: str, items: list[OrderItem]) -> Order:
        # 1. Business validation
        await self._validate_inventory(items)

        # 2. Call connector for external data
        tax = await tax_connector.calculate(items, user_id)

        # 3. Persist via DAO
        order = await orders_dao.create(user_id, items, tax)

        # 4. Side effects
        await event_bus.emit(OrderCreated(order_id=order.id, user_id=user_id))

        app_logger.info(f"Order created: {order.id} for user {user_id}")
        return order
```

### Singleton Instantiation

Managers are module-level singletons. No DI container needed for most monolith projects:

```python
# Lazy singleton
_order_manager: OrderManager | None = None

def get_order_manager() -> OrderManager:
    global _order_manager
    if _order_manager is None:
        _order_manager = OrderManager()
    return _order_manager

# Or simpler — instantiate at module level
order_manager = OrderManager()
```

DAOs and connectors follow the same pattern:

```python
from myapp.core.dao.orders_dao import orders_dao       # singleton
from myapp.connectors.tax_client import tax_connector   # singleton
```

### Manager Composition

When managers need to coordinate across domains, compose them. Never create circular imports between managers. Use an **event bus** for cross-domain side effects:

```python
# In order_manager — emits event, doesn't import notification_manager
async def create(self, user_id: str, items: list) -> Order:
    order = await orders_dao.create(user_id, items)
    await event_bus.emit(OrderCreated(order_id=order.id, user_id=user_id))
    return order

# In event_subscriptions.py — wired at startup
async def _on_order_created(event: OrderCreated):
    await notification_manager.send(
        user_id=event.user_id,
        template="order_confirmation",
        data={"order_id": event.order_id},
    )
```

**When to use events vs. direct calls:**
- **Direct call**: Manager A always needs the result from Manager B
- **Event**: Side effect that Manager A doesn't need to know about (notifications, task creation, audit logging)

> For input validation patterns (Pydantic + business rules, two-layer approach), see `security.md`.

## Data Access (DAOs)

### Transaction Boundaries

Transactions live in the DAO layer. DAOs only talk to the database — never to connectors or external services. Single operations use auto-managed connections. Multi-step operations use explicit transactions:

```python
# Single query — connection auto-managed
async def get_by_id(self, id: str) -> Order | None:
    async def query(conn):
        row = await conn.fetchrow("SELECT * FROM orders WHERE id = $1", id)
        return Order(**dict(row)) if row else None
    return await self._execute_query(query, "Failed to fetch order")

# Multi-step — explicit transaction
async def create_with_line_items(self, order: dict, items: list[dict]) -> Order:
    async def transaction(conn):
        row = await conn.fetchrow("INSERT INTO orders (...) VALUES (...) RETURNING *", ...)
        for item in items:
            await conn.execute("INSERT INTO order_items (...) VALUES (...)", ...)
        return Order(**dict(row))
    return await self._execute_in_transaction(transaction, "Failed to create order")
```

**Rules:**
- Managers never write SQL — all queries live in DAOs
- DAOs never call connectors — external API calls are managed by managers
- Use `ON CONFLICT` / upsert for idempotent writes
- Keep transactions short — never hold locks while calling external APIs

> For external service integration (connectors, retry, circuit breaker, rate limiting, timeouts), see `connectors.md`.

> For background jobs, scheduling, idempotency, and webhook handling, see `async-jobs.md`.

## Data Flow Examples

A request that only needs the database (manager → DAO):

```
POST /api/items/123/track
  │
  ├── Route: extract user, call manager
  │
  ├── Manager: validate via DAO, persist via DAO, emit event
  │     item = await items_dao.get(item_id)              # DAO read
  │     if not item: raise ResourceNotFoundException()    # Business rule
  │     tracking = await tracking_dao.create(...)         # DAO write
  │     await event_bus.emit(ItemTracked(...))            # Decoupled side effect
  │
  └── Route: return {"status": "success", "data": tracking}
```

A request that needs external data (manager → connector + DAO):

```
POST /api/orders
  │
  ├── Route: call manager
  │
  ├── Manager: enrich via connector, persist via DAO
  │     tax = await tax_connector.calculate(items)       # Connector: external API
  │     order = await orders_dao.create(user_id, items, tax)  # DAO: write to DB
  │     await event_bus.emit(OrderCreated(...))
  │
  └── Route: return {"status": "success", "data": order}
```

Note: the external call happens **before** the transaction. Never hold a DB transaction open while waiting on an external service.

## Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Business logic in route handlers | Move to manager — routes are thin |
| SQL in managers | All queries live in DAOs |
| External API calls in DAOs | DAOs only touch the database — connectors are called by managers |
| Manager A imports Manager B imports Manager A | Use event bus for cross-domain side effects |
| Hold DB transactions open during external API calls | Do the external call first, then persist in a transaction |
| One giant "AppService" class | One manager per domain, composed via events |
