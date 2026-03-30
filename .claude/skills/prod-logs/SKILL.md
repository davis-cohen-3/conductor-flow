---
name: prod-logs
description: Use when investigating production issues via GCP Cloud Logging. Covers Cloud Run, Cloud SQL, and GCE log querying, error triage, and common debugging patterns.
---

# Production Log Investigation (GCP)

STARTER_CHARACTER = ☁️

When starting, announce: "☁️ Using PROD-LOGS skill — Investigating production logs"

## Pre-check

1. Read `agent_docs/deployments.md` or equivalent to understand:
   - GCP project ID
   - Which services run where (Cloud Run, GCE, Cloud Functions)
   - Service names and regions
   - Database instance names
2. Confirm the user has `gcloud` authenticated and the correct project set

## Context Window Protection

**CRITICAL: Do not dump raw logs into the conversation.** Log output is verbose and will bloat the context window fast.

Instead:
1. Pipe log queries to a file: `gcloud logging read '...' > logs/investigation.md`
2. Save only the **relevant** lines — errors, stack traces, timestamps that matter
3. Write findings to `logs/investigation_YYYY-MM-DD.md` with a structured summary
4. Reference the file in conversation — don't paste log contents inline

```bash
# ✅ Save to file, then read only what matters
gcloud run services logs read SERVICE_NAME --limit=200 --region=REGION \
  --log-filter="severity>=ERROR" > logs/investigation.md

# ❌ Never do this — floods the context
gcloud run services logs read SERVICE_NAME --limit=200 --region=REGION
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

## Quick Diagnostics

Start here. Get the lay of the land before diving into specific logs:

```bash
# What project am I in?
gcloud config get-value project

# Service health
gcloud run services describe SERVICE_NAME --region=REGION \
  --format="table(status.conditions.type,status.conditions.status,status.conditions.message)"

# Error count last hour
gcloud logging read 'resource.type="cloud_run_revision" AND severity>=ERROR' \
  --freshness=1h --format="value(timestamp)" | wc -l

# Recent deployments
gcloud run revisions list --service=SERVICE_NAME --region=REGION --limit=5
```

## Cloud Run Logs

### View Recent Logs

```bash
# Last 100 entries
gcloud run services logs read SERVICE_NAME --limit=100 --region=REGION

# Tail in real-time
gcloud run services logs tail SERVICE_NAME --region=REGION

# Errors only
gcloud run services logs read SERVICE_NAME --limit=50 --region=REGION \
  --log-filter="severity>=ERROR"
```

### Search for Specific Errors

```bash
# Search by text
gcloud logging read 'resource.type="cloud_run_revision" AND textPayload:~"error message"' \
  --limit=50 --format="table(timestamp,textPayload)"

# Search by time range
gcloud logging read 'resource.type="cloud_run_revision"' \
  --freshness=1h --limit=100

# Search structured logs (JSON payload)
gcloud logging read 'resource.type="cloud_run_revision" AND jsonPayload.level="ERROR"' \
  --limit=50 --format="json(timestamp,jsonPayload)"

# Filter by specific revision
gcloud logging read 'resource.type="cloud_run_revision" AND resource.labels.revision_name="SERVICE_NAME-00042-abc"' \
  --limit=50
```

### Correlate by Request

If the application logs include request IDs:

```bash
# Find all logs for a specific request
gcloud logging read 'resource.type="cloud_run_revision" AND textPayload:~"req:ABCD1234"' \
  --limit=100 --format="table(timestamp,severity,textPayload)"
```

## Cloud SQL Debugging

```bash
# Connect via proxy
cloud-sql-proxy PROJECT:REGION:INSTANCE &
psql -h 127.0.0.1 -U USERNAME -d DATABASE

# Instance status
gcloud sql instances describe INSTANCE --format="table(state,settings.tier)"

# Check active connections
# (run in psql)
SELECT count(*) FROM pg_stat_activity WHERE datname = 'DATABASE';

# Slow queries (if pg_stat_statements enabled)
SELECT query, calls, mean_exec_time, total_exec_time
FROM pg_stat_statements ORDER BY mean_exec_time DESC LIMIT 10;
```

## GCE VM Logs (Scraper, Workers)

```bash
# SSH into VM
gcloud compute ssh VM_NAME --zone=ZONE

# View service logs
sudo journalctl -u SERVICE_NAME -f
sudo journalctl -u SERVICE_NAME --since="1 hour ago"

# Check service status
sudo systemctl status SERVICE_NAME

# Docker container logs (if containerized)
docker logs CONTAINER_NAME --tail=100
docker logs CONTAINER_NAME --since=1h
```

## Common Issues & Patterns

### Connection Timeout
```bash
# Check VPC connector
gcloud compute networks vpc-access connectors describe CONNECTOR \
  --region=REGION

# Check Cloud SQL instance state
gcloud sql instances describe INSTANCE --format="value(state)"
```

### Memory/CPU Issues
```bash
# Check resource limits
gcloud run services describe SERVICE_NAME --region=REGION \
  --format="yaml(spec.template.spec.containers[0].resources)"
```

### Cold Start Problems
```bash
# Check min instances
gcloud run services describe SERVICE_NAME --region=REGION \
  --format="value(spec.template.metadata.annotations.'autoscaling.knative.dev/minScale')"
```

### Secret Access Issues
```bash
# List secrets
gcloud secrets list

# Check permissions on a secret
gcloud secrets get-iam-policy SECRET_NAME
```

## Investigation Process

### Step 1: Scope the Problem

- When did it start? (check recent deployments)
- What's the error? (read error logs)
- How frequent? (error count)
- Which service? (Cloud Run, GCE, Cloud SQL)

### Step 2: Read the Logs

- Start with errors in the last hour
- Look for patterns — is it one endpoint, one user, or everything?
- Correlate with recent deploys

### Step 3: Identify Root Cause

- Application error → read stack trace, find the code
- Infrastructure → check resource limits, connections, VPC
- Database → check connections, slow queries, locks

### Step 4: Report

Summarize findings:
- **What happened**: the error and its impact
- **When**: timestamp range
- **Root cause**: what caused it
- **Evidence**: specific log entries
- **Fix**: what needs to change
