# Database Conventions

> Schema patterns, query style, migrations, and connection management.

## This Project

| Setting | Value |
|---------|-------|
| Database | PostgreSQL |
| Driver | asyncpg |
| ORM | None (raw SQL) |
| Migration tool | Custom runner (scripts/run_migrations.py) |
| Connection pooling | asyncpg pool |
| Pool size (dev) | min=2, max=10 |
| Pool size (prod) | min=1, max=5 (per Cloud Run instance) |
| Command timeout | 60s |
| DAO base path | {src/core/dao/} |

### Schema Conventions

| Convention | Value |
|-----------|-------|
| Table naming | snake_case, plural (users, orders) |
| Column naming | snake_case |
| Primary keys | UUID (`gen_random_uuid()`) |
| Timestamps | `created_at`, `updated_at` (timestamptz) |
| Soft deletes | {yes: deleted_at column / no} |

### Migration Naming

`v{from}_to_v{to}_{description}.sql` — e.g., `v2.5.0_to_v2.6.0_add_user_roles.sql`

---

## Playbook

### DAO Pattern

All SQL lives in DAO classes — managers and routes never write queries directly. Single operations use auto-managed connections; multi-step operations use explicit transactions:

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

### Transaction Rules

- Use `ON CONFLICT` / upsert for idempotent writes
- Keep transactions short — never hold locks while calling external APIs
- Do the external call first, then persist in a transaction

### Migration Safety

- **Forward-only** — never write rollback migrations, fix forward instead
- Never rename/drop columns in the same deploy that stops using them (two-step: stop using → deploy → remove)
- Batch backfills on large tables — never hold a transaction open for the whole table
- Test migrations against a copy of production data before deploying
- Version tracking in `schema_migrations` table (version, description, applied_at, status)

### Connection Management

```python
DB_POOL_MIN_SIZE = 1    # Don't hold idle connections
DB_POOL_MAX_SIZE = 5    # Cloud Run: many instances × small pool
DB_COMMAND_TIMEOUT = 60  # Kill runaway queries
```

- Cloud Run / serverless: small pools per instance (1-5)
- Traditional servers: larger pools (10-20)
- Always use DB SSL in production

### Index Strategy

- Index all foreign keys
- Index columns used in WHERE clauses and JOIN conditions
- Add unique constraints where business rules require uniqueness
- Name indexes: `idx_{table}_{columns}` (e.g., `idx_users_email`)
- Partial indexes for common filtered queries (e.g., `WHERE deleted_at IS NULL`)

### Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| SQL in managers or routes | All queries live in DAOs |
| f-string SQL (`f"WHERE id = '{input}'"`) | Parameterized queries (`WHERE id = $1`) |
| Hold transactions open during external calls | External call first, then persist |
| Drop/rename columns in the same deploy | Two deploys: stop using → remove |
| Write rollback migrations | Fix forward with a new migration |
| Large connection pools in serverless | Small pools per instance (1-5) |
| Missing command timeout | Set 60s timeout to kill runaway queries |
