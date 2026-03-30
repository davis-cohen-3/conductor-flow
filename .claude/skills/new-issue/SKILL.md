---
name: new-issue
description: Use when starting work on a new feature, bug fix, or task. Creates a git branch and matching spec folder. Full spec for features, light spec for simple fixes.
---

# New Issue

STARTER_CHARACTER = 📁

Creates a git branch and matching spec folder. The branch name IS the spec folder name — one-to-one mapping, no lookup needed.

## Usage

```
/new-issue {issue-name}
```

Examples:
- `/new-issue add-oauth-login` → full spec (feature)
- `/new-issue fix-login-timeout` → light spec (bug fix)
- `/new-issue issue-123-fix-contact-search` → light spec (bug fix)
- `/new-issue refactor-job-tracking` → full spec (refactor)

## Spec Modes

### Full Spec (features, refactors, complex work)

Triggered by: `add-*`, `refactor-*`, `issue-*` without `fix` prefix, or when the user says it's complex.

```
specs/{issue-name}/
├── brainstorm/
│   └── chunks/
├── requirements.md
├── design.md
├── tasks.md
├── deviations.md
├── sessions/
└── qa_debug_sessions/
```

### Light Spec (bug fixes, small tasks, quick changes)

Triggered by: `fix-*`, `update-*`, or when the user says it's simple.

```
specs/{issue-name}/
├── deviations.md
└── sessions/
```

Light specs skip brainstorm, requirements, design, and tasks — just track sessions and deviations. If a light spec turns out to be complex, the user can ask to upgrade it to full.

## Workflow

### Step 1: Check for Existing Folder

If `specs/{issue-name}/` already exists:
- **STOP** and warn: "Spec folder `specs/{issue-name}/` already exists. Use the existing one or choose a different name."
- Do NOT overwrite or merge.

### Step 2: Validate Issue Name

- Must be lowercase
- Must use hyphens (no spaces or underscores)
- Should be descriptive (3-7 words)

### Step 3: Create Git Branch

```bash
git checkout -b {issue-name}
```

If already on a non-main branch, ask the user if they want to branch from the current branch or from main.

### Step 4: Determine Spec Mode

Based on naming convention:
- `fix-*` or `update-*` → **light spec**
- `add-*`, `refactor-*`, `issue-*` → **full spec**

If unclear, ask: "Is this a quick fix or a larger feature?"

### Step 5: Create Directory Structure

**Full spec:**
```bash
mkdir -p specs/{issue-name}/sessions
mkdir -p specs/{issue-name}/qa_debug_sessions
mkdir -p specs/{issue-name}/brainstorm/chunks
```

**Light spec:**
```bash
mkdir -p specs/{issue-name}/sessions
```

### Step 6: Copy Templates

**Full spec:**
```bash
cp specs/_templates/requirements.md specs/{issue-name}/
cp specs/_templates/design.md specs/{issue-name}/
cp specs/_templates/tasks.md specs/{issue-name}/
cp specs/_templates/deviations.md specs/{issue-name}/
```

**Light spec:**
```bash
cp specs/_templates/deviations.md specs/{issue-name}/
```

### Step 7: Update Template Placeholders

Replace placeholders in each copied file:
- `{FEATURE_NAME}` → Title-cased issue name
- `{DATE}` → Today's date (YYYY-MM-DD)
- `{ISSUE_NUMBER}` → Extract from name if present (e.g., `issue-123-*`)

### Step 8: Confirm Creation

**Full spec output:**
```
📁 Created full spec: specs/{issue-name}/ (branch: {issue-name})

Files created:
- specs/{issue-name}/requirements.md
- specs/{issue-name}/design.md
- specs/{issue-name}/tasks.md
- specs/{issue-name}/deviations.md
- specs/{issue-name}/sessions/ (empty)
- specs/{issue-name}/qa_debug_sessions/ (empty)
- specs/{issue-name}/brainstorm/chunks/ (empty)

Next steps:
1. Use /brainstorm to explore the problem space
2. Use /synthesize to convert brainstorm into requirements.md
3. Use /design to create design.md, then /tasks to decompose into work
```

**Light spec output:**
```
📁 Created light spec: specs/{issue-name}/ (branch: {issue-name})

Files created:
- specs/{issue-name}/deviations.md
- specs/{issue-name}/sessions/ (empty)

Next steps:
1. Start working — log deviations as you go
2. Use /save-history when done or at 60% context
```

## Locating the Active Spec

**The branch name IS the spec folder name.** Any skill or hook that needs the active spec:

```bash
BRANCH=$(git branch --show-current)
SPEC_DIR="specs/${BRANCH}"
```

If `specs/${BRANCH}/` doesn't exist, the current work has no spec folder — either run `/new-issue` or use `specs/_general/`.

This convention is used by: `/save-history`, `/eval`, `/design`, `/tasks`, `/brainstorm`, `/review-requirements`, `/review-design`, `pre_compact.py` hook.

## Naming Conventions

| Pattern | Example | Spec Mode | Use Case |
|---------|---------|-----------|----------|
| `add-{desc}` | `add-contact-export` | Full | New feature |
| `issue-{N}-{desc}` | `issue-123-add-oauth` | Full | Linked to issue tracker |
| `refactor-{desc}` | `refactor-dao-layer` | Full | Code refactoring |
| `fix-{desc}` | `fix-login-timeout` | Light | Bug fix |
| `update-{desc}` | `update-email-templates` | Light | Small enhancement |

## Integration with Workflow

**Full spec workflow:**
1. `/brainstorm` → `/synthesize` → `/review-requirements`
2. `/design` → `/review-design`
3. `/tasks` → implement with mapped skills
4. `/eval` → `/update-docs` → PR

**Light spec workflow:**
1. Implement directly with the appropriate skill
2. `/eval` (if non-trivial) → `/update-docs` → PR
