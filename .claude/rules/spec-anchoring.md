Every branch/worktree must have a spec folder in `specs/`. Before starting implementation work:

1. Check if `.claude/active_spec` exists and points to a valid spec folder
2. If not, check if `specs/{branch-name}/` exists
3. If neither exists, create a minimal spec folder: `mkdir -p specs/{branch-name}/sessions` and write the path to `.claude/active_spec`

The spec folder is the anchor for session logs, decision tracking, and compaction recovery. It does NOT need full requirements/design/tasks files — a bare folder with `sessions/` is enough for ad-hoc work.

When switching to a different spec (e.g., user says "work on X instead"), update `.claude/active_spec`.
