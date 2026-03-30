---
name: test
description: Use when writing tests for existing code — unit, integration, or E2E. For adding test coverage, testing bug fixes, or writing test suites. Python/pytest focused. Different from /tdd which drives design through tests.
---

# Writing Tests

STARTER_CHARACTER = 🧪

When starting, announce: "🧪 Using TEST skill — Writing tests"

## When to Use This vs. /tdd

| This skill (`/test`) | TDD skill (`/tdd`) |
|---|---|
| Adding tests to existing code | Writing new complex code test-first |
| Covering untested paths | Design emerging from tests |
| Testing a bug fix | Building new modules |
| Writing a test suite for a feature | — |

## What Makes a Valuable Test

**A good test proves the system behaves correctly. A bad test proves the code was written.**

### Write Tests That Catch Bugs

Tests should verify **observable behavior** — what the system does, not how it does it. If you can refactor the internals without breaking any test, your tests are testing the right thing.

```python
# ✅ VALUABLE — verifies actual behavior
def test_discount_applied_to_order_total():
    order = create_order(items=[item(price=100)], coupon="SAVE20")
    assert order.total == 80  # 20% off actually applied

# ✅ VALUABLE — catches a real bug
def test_expired_coupon_is_rejected():
    with pytest.raises(CouponExpiredError):
        create_order(items=[item(price=100)], coupon="EXPIRED_CODE")

# ❌ WORTHLESS — just asserts a method was called
def test_create_order_calls_discount_service(mock_discount):
    create_order(items=[item(price=100)], coupon="SAVE20")
    mock_discount.apply.assert_called_once_with("SAVE20")  # So what? Did it work?

# ❌ WORTHLESS — tests implementation, not behavior
def test_order_uses_correct_dao_method(mock_dao):
    create_order(items=[item(price=100)])
    mock_dao.insert.assert_called_once()  # Tells us nothing about correctness
```

### The Litmus Test

Before writing a test, ask: **"If the code had a bug, would this test catch it?"**

- If the answer is "only if someone changed which method gets called" → worthless test
- If the answer is "yes, because the output/state would be wrong" → valuable test

### What NOT to Test

- **Don't assert mocks were called.** Assert the *result* of the operation instead.
- **Don't test framework behavior.** If FastAPI validates a Pydantic model, you don't need to test that Pydantic works.
- **Don't test getters/setters.** Unless they have logic.
- **Don't test private methods directly.** Test through the public interface.
- **Don't write tests just for coverage numbers.** 80% meaningful coverage beats 100% meaningless coverage.

## Pre-check

1. Read `agent_docs/index.md` for routing table
2. Read `agent_docs/testing.md` (or equivalent) — if it doesn't exist, ask the user about:
   - Test runner and config (`pytest.ini`, `pyproject.toml`)
   - Fixture patterns and shared fixtures location
   - Test database setup (real DB, sqlite, mocks)
   - How to run tests (`pytest`, `make test`, etc.)
3. **Read 2-3 existing test files** to match patterns, naming, fixture usage

## Test Organization

### File Placement

Match the project's convention. Common patterns:
- `tests/` mirror of `src/` structure: `src/services/user.py` → `tests/services/test_user.py`
- Co-located: `src/services/user.py` + `src/services/test_user.py`

### Naming

- Test files: `test_<module>.py`
- Test classes (if used): `TestClassName`
- Test functions: `test_<behavior_description>`
- Name tests for **what they verify**, not what they call:

```python
# ✅ Describes behavior
def test_expired_token_returns_401():
def test_duplicate_email_raises_conflict():
def test_admin_can_delete_other_users():

# ❌ Describes implementation
def test_validate_token():
def test_create_user():
def test_delete_endpoint():
```

## Test Types

### Unit Tests

Test a single function/method in isolation. Fast, no I/O.

```python
def test_calculate_discount_for_premium_user():
    user = User(tier="premium", tenure_months=24)

    discount = calculate_discount(user)

    assert discount == 0.15
```

**When to mock:**
- External services (APIs, email, payment)
- Time/dates (`freezegun` or `time_machine`)
- Randomness

**When NOT to mock:**
- The database (use a real test DB for integration tests)
- Internal classes/modules (test through the public interface)
- Simple value objects
- Anything where mocking would make the test assert "code was called" instead of "behavior is correct"

### Integration Tests

Test multiple components working together. Use a real database.

```python
@pytest.mark.asyncio
async def test_create_order_decrements_inventory(db_session):
    product = await create_test_product(db_session, stock=10)

    order = await order_service.create_order(
        db_session, user_id=1, items=[{"product_id": product.id, "qty": 3}]
    )

    updated_product = await product_dao.get(db_session, product.id)
    assert updated_product.stock == 7
    assert order.status == "confirmed"
```

### E2E / API Tests

Test the full request-response cycle through the API:

```python
@pytest.mark.asyncio
async def test_create_item_endpoint(client, auth_headers):
    response = await client.post(
        "/api/v1/items",
        json={"name": "Test Item", "category": "tools"},
        headers=auth_headers,
    )

    assert response.status_code == 201
    data = response.json()["data"]
    assert data["name"] == "Test Item"
    assert "id" in data
```

**E2E tests should cover:**
- Happy path with valid input
- Auth enforcement (401 without token, 403 wrong role)
- Validation errors (422 with bad input)
- Not found (404)
- Idempotency where applicable

## Fixture Patterns

### Use `conftest.py` for Shared Fixtures

```python
# tests/conftest.py
@pytest.fixture
async def db_session():
    """Provide a test database session with automatic rollback."""
    async with test_engine.begin() as conn:
        session = AsyncSession(bind=conn)
        yield session
        await conn.rollback()

@pytest.fixture
async def client(db_session):
    """Test client with overridden DB dependency."""
    app.dependency_overrides[get_db] = lambda: db_session
    async with AsyncClient(app=app, base_url="http://test") as c:
        yield c
    app.dependency_overrides.clear()
```

### Factory Fixtures for Test Data

```python
@pytest.fixture
def make_user(db_session):
    """Factory fixture for creating test users with defaults."""
    async def _make_user(**overrides):
        defaults = {"name": "Test User", "email": f"{uuid4()}@test.com", "active": True}
        defaults.update(overrides)
        return await user_dao.create(db_session, **defaults)
    return _make_user
```

## Parametrize for Variations

Use `@pytest.mark.parametrize` instead of writing near-duplicate tests:

```python
@pytest.mark.parametrize("role,expected_status", [
    ("admin", 200),
    ("user", 403),
    ("anonymous", 401),
])
async def test_delete_item_access_control(client, role, expected_status):
    headers = make_auth_headers(role=role) if role != "anonymous" else {}
    response = await client.delete("/api/v1/items/1", headers=headers)
    assert response.status_code == expected_status
```

## Process

### Step 1: Identify What to Test

- Read the code under test
- Identify the public interface (what should be tested)
- List the **behaviors** to verify (happy path, edge cases, errors)
- Check existing test coverage — don't duplicate
- Ask: "What bugs could exist here?" — write tests that would catch them

### Step 2: Determine Test Type

- Pure logic → unit test
- DB interactions → integration test
- API endpoint → E2E test
- Usually you need a mix

### Step 3: Write Tests

For each behavior:
1. **Arrange** — set up test data and dependencies
2. **Act** — call the function/endpoint
3. **Assert** — verify the *result or state*, not which methods were called

One assertion concept per test. Multiple `assert` statements are fine if they verify the same logical thing.

### Step 4: Run and Verify

```bash
# Run specific test file
pytest tests/services/test_user.py -v

# Run specific test
pytest tests/services/test_user.py::test_create_user_with_duplicate_email -v

# Run with coverage
pytest --cov=src --cov-report=term-missing
```

## Checklist

Before marking complete:
- [ ] Every test verifies behavior/outcome, not method calls
- [ ] Tests are named for behavior, not implementation
- [ ] Arrange-Act-Assert structure
- [ ] No mock assertions that just check "was this called?" without verifying the result
- [ ] Parametrize used for variations instead of copy-paste tests
- [ ] Fixtures in conftest.py for shared setup
- [ ] Tests match existing patterns in the project
- [ ] All tests pass
- [ ] No flaky tests (no sleep, no order-dependence)
