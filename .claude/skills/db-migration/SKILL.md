---
name: db-migration
description: Database migration workflow. Use when adding tables, columns, indexes, or modifying database schema. Forward-only — never rollback. Backfills go in the same migration file, not separate. Reads project conventions from agent_docs/.
---

# Database Migration

STARTER_CHARACTER = 🗄️

When starting, announce: "🗄️ Using DB-MIGRATION skill — Planning schema changes"

## Core Philosophy: Forward-Only

- **No rollback migrations.** If something is wrong, write a new forward migration to fix it.
- **Backfills go in the same migration.** If a schema change requires backfilling existing data, include the backfill in the same migration file — never as a separate migration. One migration = one logical change, complete.
- **No backward compatibility.** Old code doesn't need to work with the new schema. Deploy code and migration together.
- **Immutable after deploy.** Never edit a migration that has already run in production. Write a new one.

## Pre-check

1. Read `agent_docs/index.md` for routing table
2. Read `agent_docs/db-conventions.md` (or equivalent) — if it doesn't exist, ask the user about:
   - Migration tool (alembic, raw SQL, etc.)
   - Schema conventions (naming, types, constraints)
   - Connection handling patterns
3. Read `agent_docs/architecture.md` for data layer patterns
4. **Read existing migration files** to understand the naming format, structure, and patterns already in use — match them exactly

If no agent_docs exist, proceed with best practices and document decisions for the user.

## Critical Rule: Match Existing Format

Before writing any migration, examine the existing migrations directory:
- File naming convention (timestamps, version numbers, sequential IDs)
- SQL style (raw SQL, ORM-generated, etc.)
- Header comments or metadata format
- How version tracking works

Your migration file must look like it belongs with the rest. Do not introduce a new format.

## Process

### Step 1: Plan Schema Changes

1. Read the requirements (from spec or user description)
2. Review current schema — find existing tables, relationships, indexes
3. Plan changes:
   - New tables
   - Modified columns (add columns as nullable or with defaults — never NOT NULL without a default on existing tables)
   - New indexes (create concurrently on large tables if PostgreSQL)
   - New constraints / foreign keys
4. Present the plan to the user before writing any migration

### Step 2: Write Migration File

Using the project's migration tool and matching existing format:
1. Create the migration file following the naming convention
2. Write **only the forward migration** (`upgrade()` in alembic). Leave `downgrade()` as `pass` or raise `NotImplementedError`.
3. Migration content:
   - Table/column creation or modification
   - Index creation (use `CREATE INDEX CONCURRENTLY` for large PostgreSQL tables)
   - Constraint additions
   - Default values where appropriate

### Step 3: Update Full Schema (If Applicable)

If the project maintains a full schema file (e.g., `create_database.sql`, `schema.sql`):
1. Apply the **same changes** to the full schema file
2. Update the version header/comment
3. Both files must produce identical results — migration for upgrades, full schema for fresh installs

### Step 4: Test Migration

1. Run migration — verify it applies cleanly
2. If the project has a test database reset script, run it to verify the full schema still works
3. Run tests

### Step 5: Update Data Access Layer

1. Update models/types to reflect schema changes
2. Update queries that interact with changed tables
3. Add/update tests for data access code
4. Use `/tdd` skill for complex new data access methods, or `/dao` skill for query patterns

## Safe Patterns for Production

### Adding a Column
```sql
-- Safe: nullable, no default needed at DB level
ALTER TABLE users ADD COLUMN bio TEXT;

-- Safe: with a default (Postgres 11+ is instant for non-volatile defaults)
ALTER TABLE users ADD COLUMN status TEXT NOT NULL DEFAULT 'active';
```

### Renaming / Removing a Column (Expand-Contract)
```
Migration 1: Add new column
Code deploy: Write to both old and new columns, read from new
Migration 2: Drop old column (after confirming no reads from old)
```
Don't try to do this in one migration. Two separate deploys.

### Adding an Index on a Large Table
```sql
-- PostgreSQL: concurrent to avoid locking writes
CREATE INDEX CONCURRENTLY idx_users_email ON users(email);
```
Note: `CONCURRENTLY` cannot run inside a transaction. In alembic, use `op.execute()` outside the transaction block.

## Checklist

Before marking complete:
- [ ] Migration is forward-only (no `downgrade` logic)
- [ ] Backfill (if needed) is in the same migration file, not a separate one
- [ ] Migration file matches existing naming and format conventions
- [ ] New columns on existing tables are nullable or have defaults
- [ ] Indexes on large tables use concurrent creation
- [ ] Migration applies cleanly
- [ ] Full schema file updated (if project has one)
- [ ] Data access layer updated
- [ ] Tests pass

## Common Mistakes

- Writing rollback/downgrade logic (we don't do this)
- Putting backfill logic in a separate migration (keep it in the same file as the schema change)
- Adding NOT NULL column without default to existing table (locks table, breaks on existing rows)
- Creating indexes inline (non-concurrent) on large tables
- Editing a migration that already ran in production
- Forgetting indexes on foreign keys
- Schema changes without updating the code that reads/writes the data
