# Testing Conventions

> Test runner, structure, fixtures, naming, and coverage expectations.

## This Project

| Setting | Value |
|---------|-------|
| Test runner | pytest |
| Async plugin | pytest-asyncio |
| Coverage tool | pytest-cov |
| Min coverage | {80%} |
| Test database | {separate test DB / in-memory / fixtures} |

### Commands

```bash
# All tests
pytest tests/

# Specific file
pytest tests/unit/test_orders.py

# Specific test
pytest tests/unit/test_orders.py -k "test_create"

# With coverage
pytest --cov=src --cov-report=term-missing
```

### Structure

```
tests/
├── conftest.py         # Shared fixtures
├── unit/               # Fast, isolated (mock external deps)
│   └── test_{module}.py
└── integration/        # Real DB, real services
    └── test_{module}_integration.py
```

### Fixtures

| Fixture | Scope | Purpose |
|---------|-------|---------|
| {db_connection} | {function} | {Fresh DB connection per test} |
| {test_user} | {function} | {Authenticated user context} |

---

## Playbook

### Test Philosophy

- Test **behavior**, not implementation details
- One assertion concept per test
- Arrange-Act-Assert structure
- Naming: `test_{method}_{scenario}_{expected}` (e.g., `test_create_order_insufficient_stock_raises`)

### Unit vs. Integration

| Unit Tests | Integration Tests |
|-----------|------------------|
| Fast, isolated | Hit real database |
| Mock connectors and external services | Test full request cycle |
| Test business logic branches in managers | Test data flow end-to-end |
| One file per module: `test_{module}.py` | `test_{module}_integration.py` |

### Fixture Patterns

- Use **factory functions** over fixture data files — more explicit, easier to customize per test
- Each test starts with **clean state** — no test depends on another
- Share common fixtures in `conftest.py`, keep test-specific fixtures local

```python
# conftest.py — shared factory
@pytest.fixture
async def test_user(db_connection):
    return await create_test_user(db_connection, email="test@example.com")

# test file — local customization
@pytest.fixture
async def admin_user(db_connection):
    return await create_test_user(db_connection, email="admin@example.com", is_admin=True)
```

### What to Test

- **Always test**: business logic in managers, DAO queries with edge cases, error paths, auth/permission checks
- **Skip testing**: trivial getters/setters, framework boilerplate, third-party library internals

### Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Test implementation details (mock internals) | Test behavior (inputs → outputs) |
| Shared mutable state between tests | Clean state per test |
| Time-dependent assertions (`sleep(1)`) | Use freezegun or mock time |
| Test every getter/setter | Test meaningful behavior |
| Giant test functions with 10 assertions | One concept per test, split if needed |
| Copy-paste test setup | Extract fixtures and factory functions |
