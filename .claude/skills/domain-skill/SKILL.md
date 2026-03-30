---
name: domain-skill
description: Template for creating domain-specific workflow skills. Copy this and customize for repeatable workflows unique to a project's domain (e.g., scrapers, data pipelines, report generators).
---

# Domain-Specific Skill Template

This is a **template** — not a directly usable skill. Copy it and fill in for your domain.

## When to Create a Domain Skill

Create a domain skill when you have a **repeatable workflow** that:
- Happens more than 2-3 times in a project
- Follows a consistent pattern each time
- Is specific to the project's business domain (not general coding)
- Would benefit from step-by-step guidance to avoid mistakes

### Examples

| Domain | Workflow | Why it's a skill |
|--------|----------|-----------------|
| Melting (signals) | Create a new scraper for a signal source | Same pattern every time: parser, normalizer, tests, config |
| E-commerce | Add a new payment provider | Same integration points: webhook handler, status mapping, error handling |
| Analytics | Add a new metric pipeline | Same flow: source connector, transformer, loader, dashboard update |
| CMS | Add a new content type | Same setup: model, API, admin UI, permissions, migrations |

---

## Skill Template

Copy everything below this line into a new `SKILL.md` file:

```markdown
---
name: {skill-name}
description: Use when {trigger condition}. {One-line summary of what it does}.
---

# {Skill Title}

STARTER_CHARACTER = {emoji}

When starting, announce: "{emoji} Using {SKILL-NAME} skill — {action}"

## Pre-check

1. Read `agent_docs/index.md` for routing table
2. Read `agent_docs/{relevant-doc}.md` for domain conventions
3. **Read 2-3 existing examples** of this pattern in the codebase — match them exactly

## Core Principles

{List 3-5 rules that apply every time this workflow runs}

## Process

### Step 1: {First step name}

{What to do, what to check, what to produce}

### Step 2: {Second step name}

{What to do, what to check, what to produce}

### Step 3: {Third step name}

{What to do, what to check, what to produce}

## Common Mistakes

- {Mistake 1 — what people get wrong}
- {Mistake 2}
- {Mistake 3}

## Checklist

Before marking complete:
- [ ] {Criterion 1}
- [ ] {Criterion 2}
- [ ] Matches existing patterns in codebase
- [ ] Tests pass
```

## How to Register

After creating the skill file at `.claude/skills/{skill-name}/SKILL.md`, it will be automatically picked up by Claude Code. No additional registration needed.
