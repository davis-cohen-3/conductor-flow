---
name: local-logs
description: Use when investigating local development issues by reading log files in the project's logs/ directory. Covers log searching, filtering, and correlating errors across services.
---

# Local Log Investigation

STARTER_CHARACTER = 📋

When starting, announce: "📋 Using LOCAL-LOGS skill — Reading local log files"

## Pre-check

1. Find the project's log directory — check common locations:
   - `logs/`
   - `log/`
   - Check `agent_docs/architecture.md` or project config for custom log paths
2. List available log files to understand what's being logged

```bash
ls -la logs/
```

## Context Window Protection

**CRITICAL: Do not dump raw logs into the conversation.** Log files are verbose and will bloat the context window fast.

Instead:
1. Pipe grep/tail output to a file: `grep "ERROR" logs/app.log > logs/investigation.md`
2. Save only the **relevant** lines — errors, stack traces, timestamps that matter
3. Write findings to `logs/investigation_YYYY-MM-DD.md` with a structured summary
4. Reference the file in conversation — don't paste log contents inline

```bash
# ✅ Save to file, then read only what matters
grep -B5 -A10 "ERROR" logs/app.log > logs/investigation.md

# ❌ Never do this — floods the context
cat logs/app.log
tail -n 500 logs/app.log
```

When writing the investigation file, use this structure:

```markdown
# Log Investigation — YYYY-MM-DD

## Summary
One-line description of the issue.

## Key Errors
(paste only the relevant log lines)

## Timeline
- HH:MM — first occurrence
- HH:MM — last occurrence

## Root Cause
What went wrong and why.

## Fix
What needs to change.
```

## Reading Logs

### Tail Recent Activity

```bash
# Follow a log file in real-time
tail -f logs/app.log

# Last 100 lines
tail -n 100 logs/app.log

# Multiple log files at once
tail -f logs/app.log logs/worker.log
```

### Search for Errors

```bash
# Find all errors
grep -i "error\|exception\|traceback" logs/app.log

# Errors in the last N lines
tail -n 500 logs/app.log | grep -i "error\|exception"

# Errors with surrounding context (5 lines before and after)
grep -B5 -A5 "ERROR" logs/app.log

# Count errors by type
grep -oP '(?<=ERROR: )\w+' logs/app.log | sort | uniq -c | sort -rn
```

### Filter by Time

```bash
# Logs from a specific time range (format depends on log format)
grep "2026-03-30 14:" logs/app.log

# Logs from the last hour (if timestamps are ISO format)
awk -v d="$(date -v-1H +%Y-%m-%dT%H:%M)" '$0 >= d' logs/app.log
```

### Filter by Request/User

```bash
# Find all logs for a specific request ID
grep "req:ABCD1234" logs/app.log

# Find all logs for a specific user
grep "uid:USER_ID" logs/app.log
```

## Correlating Across Services

When multiple services log to the same `logs/` directory:

```bash
# Find the same request across services
grep "req:ABCD1234" logs/*.log

# Timeline of events across all logs
grep "req:ABCD1234" logs/*.log | sort -t' ' -k1,2
```

## Python Log Levels

Standard Python logging levels to filter on:

| Level | When to search |
|-------|---------------|
| `CRITICAL` | System-breaking failures |
| `ERROR` | Operation failures, exceptions |
| `WARNING` | Unexpected but handled situations |
| `INFO` | Normal operation events |
| `DEBUG` | Detailed diagnostic information |

```bash
# Only errors and above
grep -E "ERROR|CRITICAL" logs/app.log

# Everything except debug
grep -vE "DEBUG" logs/app.log
```

## Common Patterns

### Stack Trace Extraction

Python tracebacks span multiple lines. Extract the full trace:

```bash
# Find traceback and print until next log entry
grep -A 30 "Traceback" logs/app.log | head -50
```

### Log Rotation

If logs are rotated (`app.log.1`, `app.log.2`, etc.):

```bash
# Search across all rotated files
grep "ERROR" logs/app.log*

# Search compressed rotated files
zgrep "ERROR" logs/app.log.*.gz
```

## Investigation Process

### Step 1: Find the Error

- Check most recent logs for errors
- Get the timestamp range of the issue
- Identify which log file(s) are relevant

### Step 2: Get Context

- Read surrounding lines for the full picture
- Trace the request from start to failure
- Check if other services show related errors

### Step 3: Correlate

- Match timestamps across log files
- Use request IDs or user IDs to trace flow
- Check if the issue started after a specific event

### Step 4: Report

Summarize:
- **Error**: what went wrong
- **Location**: file:line from stack trace
- **Trigger**: what caused it
- **Frequency**: one-off or recurring
