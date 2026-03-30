---
name: dao
description: Use when writing database queries, DAO methods, or data access logic. Covers atomicity, transactions, performance, and safe query patterns. Python focused (SQLAlchemy, asyncpg, raw SQL).
---

# Data Access Objects & Queries

STARTER_CHARACTER = 🗃️

When starting, announce: "🗃️ Using DAO skill — Writing data access logic"

## Pre-check

1. Read `agent_docs/index.md` for routing table
2. Read `agent_docs/db-conventions.md` (or equivalent) — if it doesn't exist, ask the user about:
   - ORM or query builder (SQLAlchemy, raw asyncpg, etc.)
   - Connection/session management pattern
   - Transaction handling pattern
   - Naming conventions for DAO classes/methods
3. **Read 2-3 existing DAO/repository files** to match patterns exactly

If no agent_docs exist, proceed with best practices and document decisions for the user.

## Core Principles

### Single Responsibility

Each DAO owns one table (or one closely related group of tables). Don't let DAOs sprawl across unrelated tables.

```
✅  UserDAO       → users table
✅  OrderDAO      → orders + order_items tables
❌  MiscDAO       → users + orders + products + logs
```

### Atomicity & Transactions

**Default: every public DAO method is atomic.** Either all changes commit or none do.

#### Simple Operations (single query)
Individual INSERT/UPDATE/DELETE are inherently atomic — no explicit transaction needed:

```python
async def create_user(self, name: str, email: str) -> User:
    query = users.insert().values(name=name, email=email).returning(users)
    return await self.db.fetch_one(query)
```

#### Multi-Step Operations (transaction required)
When a method performs multiple writes that must succeed or fail together, wrap in a transaction:

```python
async def transfer_credits(self, from_id: int, to_id: int, amount: int) -> None:
    async with self.db.transaction():
        await self.db.execute(
            accounts.update().where(accounts.c.id == from_id)
            .values(balance=accounts.c.balance - amount)
        )
        await self.db.execute(
            accounts.update().where(accounts.c.id == to_id)
            .values(balance=accounts.c.balance + amount)
        )
```

#### Transaction Rules
- **Never nest transactions** unless using savepoints explicitly
- **Keep transactions short** — no API calls, no slow computation inside a transaction
- **Let exceptions propagate** — the transaction context manager handles rollback on exception
- **Don't catch and swallow errors inside transactions** — this silently commits partial work

### The Service Layer Owns Orchestration

DAOs do data access. If you need to coordinate across multiple DAOs, that logic belongs in a service/manager:

```python
# ✅ Service orchestrates, each DAO does its part
async def place_order(self, user_id: int, items: list[CartItem]) -> Order:
    async with self.db.transaction():
        order = await self.order_dao.create(user_id)
        await self.order_dao.add_items(order.id, items)
        await self.inventory_dao.decrement_stock(items)
        return order

# ❌ DAO reaching into another DAO's table
async def create_order(self, user_id: int, items: list) -> Order:
    # Don't do inventory updates here — that's inventory_dao's job
```

## Query Patterns

### Always Parameterize

Never interpolate values into SQL. Always use parameterized queries:

```python
# ✅ Parameterized
await db.fetch_one("SELECT * FROM users WHERE id = $1", user_id)
await db.fetch_one(users.select().where(users.c.id == user_id))

# ❌ SQL injection risk
await db.fetch_one(f"SELECT * FROM users WHERE id = {user_id}")
```

### Select Only What You Need

Don't `SELECT *` in production queries. Select the columns you actually use:

```python
# ✅ Explicit columns
query = select(users.c.id, users.c.name, users.c.email).where(users.c.active == True)

# ❌ Selecting everything
query = select(users).where(users.c.active == True)
```

Exception: when you genuinely need all columns and the table is narrow.

### Pagination — Always Limit

Every list query must have a `LIMIT`. No unbounded result sets:

```python
async def list_users(self, offset: int = 0, limit: int = 20) -> list[User]:
    query = (
        users.select()
        .order_by(users.c.created_at.desc())
        .offset(offset)
        .limit(limit)
    )
    return await self.db.fetch_all(query)
```

### Prevent N+1 Queries

If you need related data, fetch it in one query or batch:

```python
# ✅ JOIN or subquery — one round trip
query = (
    select(orders, users.c.name)
    .join(users, orders.c.user_id == users.c.id)
    .where(orders.c.status == "pending")
)

# ✅ Batch fetch — two round trips max
user_ids = [o.user_id for o in orders]
users = await self.user_dao.get_by_ids(user_ids)

# ❌ N+1 — one query per order
for order in orders:
    user = await self.user_dao.get_by_id(order.user_id)
```

### Upserts

Use `ON CONFLICT` for idempotent writes:

```python
from sqlalchemy.dialects.postgresql import insert

stmt = insert(users).values(email=email, name=name)
stmt = stmt.on_conflict_do_update(
    index_elements=["email"],
    set_={"name": stmt.excluded.name, "updated_at": func.now()},
)
await self.db.execute(stmt)
```

### Bulk Operations

For inserting/updating many rows, use bulk methods — not loops:

```python
# ✅ Bulk insert
await self.db.execute_many(
    users.insert(),
    [{"name": n, "email": e} for n, e in batch]
)

# ❌ Loop insert
for name, email in batch:
    await self.db.execute(users.insert().values(name=name, email=email))
```

## Performance Considerations

- **Index-aware queries**: Check that WHERE and JOIN columns have indexes. If adding a new query pattern, consider whether a new index is needed (use `/db-migration` skill).
- **EXPLAIN before shipping**: For complex queries, run `EXPLAIN ANALYZE` to verify the query plan uses indexes.
- **Connection pool awareness**: Don't hold connections longer than necessary. Avoid doing non-DB work (API calls, file I/O) while holding a connection.
- **Batch size limits**: When doing bulk operations, chunk into batches (500-1000 rows) to avoid overwhelming the connection.

## Process

### Step 1: Define the Data Access Need

- What data is being read or written?
- Which table(s) are involved?
- Does this need a transaction (multiple writes)?
- Which existing DAO does this belong in (or does it need a new one)?

### Step 2: Match Existing Patterns

Read existing DAO files. Match:
- Method naming conventions (`get_`, `list_`, `create_`, `update_`, `delete_`)
- Return types (raw dicts, dataclasses, Pydantic models)
- Error handling patterns
- Connection/session usage

### Step 3: Write with Tests

1. Write the test — what should the query return/do?
2. Write the DAO method
3. Run tests
4. Check query performance (EXPLAIN for complex queries)

Use `/tdd` for complex multi-query methods. For simple single-query methods, write directly with tests.

## Checklist

Before marking complete:
- [ ] All queries are parameterized (no string interpolation)
- [ ] Multi-write operations wrapped in transactions
- [ ] List queries have LIMIT/pagination
- [ ] No N+1 patterns
- [ ] Matches existing DAO patterns in codebase
- [ ] Tests cover success case, not-found, and constraint violations
- [ ] Tests pass
