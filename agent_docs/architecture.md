# Architecture

> System layout, layers, file structure, and domain concepts.

## This Project

### System Overview

{Describe the high-level system: what services exist and how they communicate}

### Stack

| Layer | Technology |
|-------|-----------|
| API Framework | FastAPI |
| Database | PostgreSQL |
| DB Driver | asyncpg |
| Validation | Pydantic v2 |
| Task Scheduling | APScheduler |
| Error Tracking | Sentry |
| Containerization | Docker |
| Cloud | GCP (Cloud Run) |

### File Structure

```
src/
├── api/                       # HTTP handlers (thin route files)
├── core/                      # Business logic & data layer
│   ├── {domain}_manager.py    # Orchestration (flat, one per domain)
│   ├── dao/                   # Data access (SQL only)
│   └── models/                # Pydantic models
├── connectors/                # External API wrappers
└── infra/                     # Logging, middleware, config
scripts/                       # Migration runner, utilities
tests/
├── unit/
└── integration/
```

### Module Map

Vertical slices showing which components exist at each layer per domain:

```
              │ {users}        │ {orders}       │ {billing}      │ {notifications} │
──────────────┼────────────────┼────────────────┼────────────────┼─────────────────┤
API           │ {user_routes}  │ {order_routes} │ {billing_routes}│ —              │
Manager       │ {user_manager} │ {order_manager}│ {billing_manager}│{notif_manager}│
DAO           │ {users_dao}    │ {orders_dao}   │ {billing_dao}  │ {notif_dao}     │
Connector     │ —              │ —              │ {stripe}       │ {sendgrid}      │
Async Jobs    │ —              │ —              │ —              │ {send_pending}  │
```

> **Reading this map:** Each column is a domain (vertical slice). Each row is a layer. A `—` means that domain doesn't have a component at that layer. Every non-empty cell maps to an actual file or module in the codebase.

### Domain Concepts

| Concept | Description |
|---------|-------------|
| {User} | {Primary entity, authenticated via JWT} |
| {Order} | {Core business object} |

### Cross-Domain Communication

```
{user_manager} ──event──► {notif_manager}    (UserCreated → send welcome email)
{order_manager} ──event──► {billing_manager}  (OrderCreated → charge payment)
{order_manager} ──event──► {notif_manager}    (OrderShipped → send tracking email)
```

> Fill in the actual event flows between domains. Use `──event──►` for async events, `──call──►` for direct imports.

---

## Playbook

### Layer Boundaries

```
Route (thin)          → HTTP concerns only: parse input, call manager, format response
  │
Manager / Service     → Business logic, validation, orchestration, event emission
  │
  ├── DAO             → SQL, transactions, data access
  └── Connector       → Third-party API wrappers
```

- **Routes** handle HTTP — extract auth context, call one manager method, return the result
- **Managers** orchestrate — call DAOs for persistence, connectors for external data
- **DAOs** own SQL — all queries live here, never in managers or routes
- **Connectors** own external APIs — never called by DAOs, only by managers

### Module Map Convention

The module map (in "This Project" above) is the canonical view of what exists. When adding a new domain:

1. Add a column to the map
2. Create the files at each layer you need (not every domain needs every layer)
3. A domain without a connector is normal — it just doesn't talk to external APIs
4. A domain without routes is normal — it's internal (e.g., notifications triggered by events only)

When `/fill-docs` runs, it auto-discovers modules by scanning `src/api/`, `src/core/`, `src/connectors/` and builds the map.

### Dependency Rules

- Dependencies flow **top-down only**: routes → managers → DAOs/connectors
- **Never** create circular imports between managers
- Use an **event bus** for cross-domain side effects (Manager A emits, Manager B subscribes)
- DAOs and connectors don't know about each other — the manager orchestrates

### Singleton Pattern

Managers, DAOs, and connectors are module-level singletons:

```python
# Instantiate at module level
order_manager = OrderManager()

# Import the singleton
from myapp.core.order_manager import order_manager
```

### Related Docs

- `backend-patterns.md` — manager/DAO implementation patterns, data flow examples
- `api-conventions.md` — route handler conventions, response format
- `db-conventions.md` — query patterns, migrations, connection pooling
- `connectors.md` — external API integration patterns
