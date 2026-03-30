# Code Quality

> Universal code quality principles. Fail fast, keep it simple, no noise.

## This Project

| Setting | Value |
|---------|-------|
| Formatter | {ruff format} |
| Linter | {ruff check} |
| Type checker | {mypy / pyright / none} |
| Pre-commit hooks | {ruff, pytest} |
| Max function length | {30-40 lines} |
| Python version | {3.12} |

---

## Playbook

### Core Principles

### Fail Fast

Surface errors immediately. Don't let bad state propagate.

```python
# Good — fail at the boundary
def process_order(order_id: str, items: list[Item]) -> Order:
    if not items:
        raise ValidationException("Order must have at least one item")
    ...

# Bad — check deep in the call stack, or worse, return None
def process_order(order_id, items):
    ...
    for item in items:  # silently does nothing if empty
        ...
```

- Validate inputs at the entry point, not three layers deep
- Raise exceptions, don't return error codes or None
- Required config missing at startup? Crash. Don't limp along in a broken state.
- Failed assertion? Throw. Don't log a warning and continue with garbage data.

### Keep It Simple (KISS)

The simplest solution that works is the best solution.

```python
# Good — direct, obvious
async def get_user(user_id: str) -> User:
    user = await users_dao.get_by_id(user_id)
    if not user:
        raise ResourceNotFoundException("User not found")
    return user

# Bad — over-abstracted, pattern-for-the-sake-of-pattern
async def get_user(user_id: str) -> User:
    return await UserRetrievalStrategy(
        repository=UserRepositoryFactory.create(),
        validator=UserExistenceValidator(),
    ).execute(user_id)
```

- Three similar lines of code is better than a premature abstraction
- Don't design for hypothetical future requirements
- If you can say it in one function, don't spread it across three classes
- Add complexity only when the current approach breaks

### Don't Repeat Yourself (DRY) — But Don't Over-DRY

Extract when you have **three or more** occurrences of genuinely identical logic. Two similar blocks are not yet a pattern.

```python
# Two similar blocks — leave them. They'll likely diverge.
# Three identical blocks — now extract.

# Good extraction — shared logic, single responsibility
async def require_resource(dao, resource_id: str, name: str):
    resource = await dao.get_by_id(resource_id)
    if not resource:
        raise ResourceNotFoundException(f"{name} not found")
    return resource

# Bad extraction — forcing unrelated things into a shared function
def handle_thing(type: str, data: dict):  # god function that branches on type
    if type == "user": ...
    elif type == "order": ...
```

### YAGNI (You Aren't Gonna Need It)

Don't build it until you need it.

- No feature flags for features that don't exist yet
- No plugin systems for a single implementation
- No config options for values that never change
- No backwards-compatibility shims for internal code

## Naming

### Be Descriptive, Not Verbose

Names should be clear at a glance. Short is fine if unambiguous in context.

```python
# Good
user = await get_user(user_id)
total = sum(item.price for item in items)
is_active = account.status == "active"

# Bad — unclear
u = await get_u(uid)
t = sum(i.p for i in items)
flag = account.status == "active"

# Also bad — needlessly verbose
current_authenticated_user_object = await get_authenticated_user_by_id(user_id_string)
```

### Conventions

| Thing | Convention | Example |
|-------|-----------|---------|
| Functions/methods | Verb-noun, snake_case | `get_user`, `create_order`, `is_valid_email` |
| Classes | PascalCase, noun | `OrderManager`, `UserResponse` |
| Constants | UPPER_SNAKE_CASE | `MAX_RETRIES`, `DEFAULT_TIMEOUT_MS` |
| Booleans | `is_`, `has_`, `can_`, `should_` prefix | `is_active`, `has_permission` |
| Private | Leading underscore | `_validate_input`, `_cache` |

## Comments

### Don't Comment What — Comment Why

Code tells you **what** it does. Comments explain **why** it does it that way.

```python
# Good — explains a non-obvious decision
# Use exponential backoff to avoid overwhelming the API during outages
wait = min(base * (2 ** attempt), max_wait)

# Deliberately mutating in-place for performance with 100k+ items
items.sort(key=lambda x: x.score, reverse=True)

# Good — documents a gotcha
# Apollo API returns 200 with error body on rate limit (not 429)
if response.status_code == 200 and "error" in data:
    raise RateLimitException(...)

# Bad — states the obvious
# Increment counter by 1
count += 1

# Get the user's email
email = user.email

# Check if the list is empty
if not items:
```

### No Docstring Noise

Don't add docstrings to every function. Add them when the function signature alone isn't enough:

```python
# No docstring needed — the signature says it all
async def get_user_by_id(user_id: str) -> User | None:
    ...

# Docstring warranted — non-obvious behavior
async def enrich_company(domain: str) -> Company:
    """Fetches company data from Apollo. Uses cached data if enriched within 30 days.
    Raises SystemOperationException if Apollo is unreachable after retries."""
    ...
```

**Never** add boilerplate docstrings that just restate the function name and parameters.

## Structure

### Early Returns Over Deep Nesting

```python
# Good — flat, scannable
async def update_order(order_id: str, user_id: str, data: dict) -> Order:
    order = await orders_dao.get_by_id(order_id)
    if not order:
        raise ResourceNotFoundException("Order not found")
    if order.user_id != user_id:
        raise AuthorizationException("Not your order")
    if order.status == "shipped":
        raise ValidationException("Cannot modify shipped order")

    return await orders_dao.update(order_id, data)

# Bad — nested pyramid
async def update_order(order_id, user_id, data):
    order = await orders_dao.get_by_id(order_id)
    if order:
        if order.user_id == user_id:
            if order.status != "shipped":
                return await orders_dao.update(order_id, data)
            else:
                raise ValidationException("Cannot modify shipped order")
        else:
            raise AuthorizationException("Not your order")
    else:
        raise ResourceNotFoundException("Order not found")
```

### Small Functions, Clear Responsibility

- Functions should do one thing
- If a function is over 30-40 lines, consider splitting it
- If you need a comment to separate sections within a function, those sections are probably separate functions

```python
# Good — each step is its own function
async def create_order(user_id: str, items: list[Item]) -> Order:
    validated = await validate_inventory(items)
    tax = await calculate_tax(validated, user_id)
    order = await orders_dao.create(user_id, validated, tax)
    await event_bus.emit(OrderCreated(order_id=order.id))
    return order

# Bad — monolith function with comment separators
async def create_order(user_id, items):
    # --- Validate inventory ---
    for item in items:
        stock = await inventory_dao.get(item.id)
        if stock < item.qty:
            raise ...
    # --- Calculate tax ---
    subtotal = sum(...)
    tax_rate = await tax_dao.get_rate(...)
    tax = subtotal * tax_rate
    # --- Create order ---
    ...
    # --- Send notification ---
    ...
```

### No Magic Numbers

```python
# Good — named constants
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30
CIRCUIT_BREAKER_THRESHOLD = 5
BACKOFF_BASE_SECONDS = 2

if failed_attempts >= MAX_LOGIN_ATTEMPTS:
    lock_until = now + timedelta(minutes=LOCKOUT_DURATION_MINUTES)

# Bad — magic numbers
if failed_attempts >= 5:
    lock_until = now + timedelta(minutes=30)
```

## Async Best Practices

### Parallelize Independent Work

```python
# Good — concurrent when results are independent
users, orders, stats = await asyncio.gather(
    get_users(),
    get_orders(),
    get_stats(),
)

# Bad — sequential when they don't depend on each other
users = await get_users()
orders = await get_orders()
stats = await get_stats()
```

### Never Block the Event Loop

```python
# Good — async I/O
data = await httpx_client.get(url)

# Bad — blocking I/O in async context
data = requests.get(url)  # Blocks the entire event loop
```

## Error Handling

**Principles** (keep here — code quality concern):
- Raise domain exceptions, don't return None or error dicts
- Catch specific exceptions, not bare `except Exception`
- Never swallow exceptions silently (`except: pass`)
- Re-raise with context using `from e`

> For exception hierarchy, decorator patterns, and error response safety, see `error-handling.md`.

## Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Verbose comments that restate the code | Comment only the "why", not the "what" |
| Docstrings on every function | Docstrings only when signature isn't self-explanatory |
| Return None for errors | Raise domain exceptions |
| `except Exception: pass` | Catch specific exceptions, log, re-raise |
| Deep nesting (3+ levels) | Early returns |
| Magic numbers | Named constants |
| Premature abstraction (DRY at 2 occurrences) | Extract at 3+, when the pattern is proven |
| Feature flags for unbuilt features | Build it when you need it (YAGNI) |
| Sequential awaits for independent calls | `asyncio.gather()` for parallel execution |
| Blocking I/O in async code (`requests`, `open`) | Use async equivalents (`httpx`, `aiofiles`) |
| God functions (100+ lines with comment separators) | Small functions, one responsibility each |
| `# TODO: fix later` without context | Either fix it now or create a tracked issue |

## Before Writing Code

1. Read this document
2. Check existing patterns in the codebase — follow them
3. Follow established conventions over personal preference
4. When in doubt, keep it simple
