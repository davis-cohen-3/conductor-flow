# Learnings

A system for capturing and promoting recurring patterns from development sessions.

## How It Works

### 1. Capture

When you run `/save-history`, learnings are extracted and saved to `raw/`:

```
learnings/raw/{date}_{issue}.md
```

Each file captures:
- What worked well
- Mistakes caught
- New conventions discovered
- Pain points encountered

### 2. Promote

Run `/learnings` to analyze raw learnings for recurring patterns. When a pattern appears in 3+ sessions, it's a candidate for promotion to `patterns/`:

```
learnings/patterns/{pattern-name}.md
```

Promotion requires user approval.

### 3. Apply

Promoted patterns are referenced in CLAUDE.md and read by agents when working in related areas. They become part of the project's institutional knowledge.

## Directory Structure

```
learnings/
├── README.md
├── raw/              # Session learnings from /save-history
│   ├── 2026-03-15_event-bus.md
│   └── 2026-03-20_auth-module.md
└── patterns/         # Promoted recurring patterns
    ├── always-check-migration.md
    └── auth-middleware-order.md
```

## Pattern File Format

```markdown
# {Pattern Name}

**Identified:** {date}
**Evidence:** {list of raw learning files}

## Pattern
{Description}

## Why It Matters
{Consequences of ignoring this}

## Rule
{Concrete, actionable guideline}
```
