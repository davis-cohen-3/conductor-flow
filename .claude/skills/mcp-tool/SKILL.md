---
name: mcp-tool
description: Use when adding a new tool to an existing MCP server. Covers the @mcp.tool decorator pattern, parameter handling, error handling, and testing. Python/FastMCP focused.
---

# Adding MCP Tools

STARTER_CHARACTER = 🔌

When starting, announce: "🔌 Using MCP-TOOL skill — Adding a tool to an existing server"

## Pre-check

1. Find the existing MCP server code — look for `FastMCP` instantiation
2. **Read 2-3 existing tools** in the server to match patterns exactly
3. Understand what the new tool needs to do

## Core Pattern

```python
@mcp.tool
def tool_name(param1: str, param2: int = 10) -> dict:
    """Clear description of what this tool does.

    The docstring becomes the tool description that the LLM sees.
    Make it specific — the LLM uses this to decide when to call the tool.
    """
    result = do_something(param1, param2)
    return {"data": result}
```

## Parameter Handling

### Type Annotations Are Required

FastMCP uses type annotations to generate the tool schema:

```python
# ✅ Typed — LLM knows what to send
@mcp.tool
def search_users(query: str, limit: int = 20, active_only: bool = True) -> list[dict]:
    ...

# ❌ Untyped — LLM has to guess
@mcp.tool
def search_users(query, limit=20, active_only=True):
    ...
```

### Supported Types

- Basic: `str`, `int`, `float`, `bool`
- Collections: `list[str]`, `dict[str, Any]`
- Optional: `str | None = None`
- Enums: `Literal["asc", "desc"]` or `enum.Enum` subclasses
- Pydantic models for complex input

### Parameter Descriptions

Use `Annotated` for parameter descriptions the LLM will see:

```python
from typing import Annotated

@mcp.tool
def get_logs(
    service: Annotated[str, "The service name to fetch logs for"],
    hours: Annotated[int, "How many hours back to search"] = 1,
    severity: Annotated[str, "Minimum severity: DEBUG, INFO, WARNING, ERROR"] = "INFO",
) -> str:
    """Fetch recent logs for a service."""
    ...
```

### Dependency Injection (Hidden Params)

Use `Depends()` for values the LLM shouldn't control:

```python
from fastmcp.dependencies import Depends

def get_db_connection():
    return create_connection()

@mcp.tool
def query_data(
    table: str,
    db = Depends(get_db_connection),  # Hidden from LLM
) -> list[dict]:
    """Query data from a table."""
    return db.fetch_all(table)
```

## Return Values

- **Strings** → returned as text content
- **Dicts/lists** → returned as structured JSON content
- **Pydantic models** → automatically serialized

Keep return values focused. Don't return entire database tables.

## Error Handling

```python
from fastmcp.tools.tool import ToolError

@mcp.tool
def delete_item(item_id: str) -> dict:
    """Delete an item by ID."""
    item = db.get(item_id)
    if not item:
        raise ToolError(f"Item {item_id} not found")

    db.delete(item_id)
    return {"deleted": item_id}
```

- Raise `ToolError` for expected errors (not found, validation, permissions)
- Let unexpected errors propagate — FastMCP handles them
- Never silently swallow errors

## Context Access

For logging and progress reporting:

```python
from fastmcp import Context

@mcp.tool
async def process_data(uri: str, ctx: Context) -> dict:
    """Process data from a resource."""
    await ctx.info(f"Processing {uri}")
    data = await ctx.read_resource(uri)
    await ctx.report_progress(progress=50, total=100)
    result = transform(data)
    return {"result": result}
```

## Tool Annotations

Add metadata hints for the client:

```python
@mcp.tool(
    annotations={
        "readOnlyHint": True,       # Doesn't modify anything
        "idempotentHint": True,     # Safe to retry
        "openWorldHint": True,      # Calls external services
    }
)
def search_external(query: str) -> list[dict]:
    """Search an external API."""
    ...
```

## Process

### Step 1: Define the Tool

- What does it do? (one sentence — this becomes the docstring)
- What parameters does it need?
- What does it return?
- Is it read-only or does it modify state?

### Step 2: Match Existing Patterns

Read existing tools in the server. Match:
- Sync vs async convention
- Return format
- Error handling pattern
- Parameter style (Annotated vs plain)

### Step 3: Write the Tool

1. Function with decorator, types, and docstring
2. Implement the logic
3. Add error handling
4. Test manually by calling the tool

### Step 4: Test

```python
def test_search_users():
    result = search_users(query="test", limit=5)
    assert isinstance(result, list)
    assert len(result) <= 5
```

## Checklist

Before marking complete:
- [ ] Docstring clearly describes what the tool does (LLM reads this)
- [ ] All parameters have type annotations
- [ ] Important parameters have descriptions via `Annotated`
- [ ] Error cases raise `ToolError`, not silent failures
- [ ] Return value is focused (not dumping entire datasets)
- [ ] Matches existing tools in the server
- [ ] Tested
