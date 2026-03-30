---
name: mcp-server
description: Use when creating a new MCP server from scratch. Covers project setup with uv, FastMCP server configuration, tool/resource/prompt registration, transport options, and client config. Python/FastMCP focused.
---

# Creating an MCP Server

STARTER_CHARACTER = 🏗️

When starting, announce: "🏗️ Using MCP-SERVER skill — Scaffolding a new MCP server"

## Pre-check

1. Determine the server's purpose — what capabilities will it expose?
2. Check if an existing server already covers this domain (don't create redundant servers)
3. Decide transport: **stdio** (local, Claude Desktop/Code) or **HTTP** (remote, multi-client)

## Project Structure

### Minimal Server (single file)

For small servers with a few tools:

```
my-mcp-server/
├── server.py
├── pyproject.toml
└── README.md
```

### Modular Server (multiple files)

For servers with many tools or complex logic:

```
my-mcp-server/
├── src/
│   └── my_server/
│       ├── __init__.py
│       ├── server.py       # FastMCP instance + startup
│       ├── tools/          # Tool definitions
│       │   ├── __init__.py
│       │   ├── search.py
│       │   └── manage.py
│       └── lib/            # Shared utilities
│           └── __init__.py
├── tests/
│   └── test_tools.py
├── pyproject.toml
└── README.md
```

## Scaffolding Steps

### Step 1: Initialize Project

```bash
mkdir my-mcp-server && cd my-mcp-server
uv init
uv add fastmcp
```

### Step 2: Create the Server

```python
# server.py
from fastmcp import FastMCP

mcp = FastMCP(
    name="MyServer",
    instructions="Description of what this server provides. The client sees this.",
)

@mcp.tool
def hello(name: str) -> str:
    """Say hello to someone."""
    return f"Hello, {name}!"

if __name__ == "__main__":
    mcp.run()
```

### Step 3: Run It

Two ways to run:

```bash
# Option 1: Direct execution
uv run server.py

# Option 2: FastMCP CLI (doesn't need __main__ block)
fastmcp run server.py:mcp
```

### Step 4: Add Tools

Use the `/mcp-tool` skill for adding individual tools. Key rules:
- Clear docstrings (LLM reads them to decide when to call)
- Type annotations on all parameters
- Focused return values
- `ToolError` for expected errors

### Step 5: Add Resources (if needed)

Resources are read-only data the LLM can pull:

```python
@mcp.resource("config://settings")
def get_settings() -> dict:
    """Current server configuration."""
    return load_settings()

# Parameterized resource template
@mcp.resource("data://users/{user_id}")
def get_user(user_id: str) -> dict:
    """User profile data."""
    return db.get_user(user_id)
```

### Step 6: Add Prompts (if needed)

Reusable prompt templates:

```python
@mcp.prompt
def analyze_data(dataset: str) -> str:
    """Create a prompt for analyzing a dataset."""
    return f"Analyze the following dataset and provide insights:\n\n{dataset}"
```

## Transport Configuration

### stdio (Local — Claude Desktop / Claude Code)

Default transport. Used for local integrations:

```python
if __name__ == "__main__":
    mcp.run()  # stdio by default
```

**Claude Code config** (`.claude/settings.json`):
```json
{
  "mcpServers": {
    "my-server": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/my-mcp-server", "server.py"]
    }
  }
}
```

**Claude Desktop config** (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):
```json
{
  "mcpServers": {
    "my-server": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/my-mcp-server", "server.py"]
    }
  }
}
```

**Important:** Use absolute paths in config, not relative.

### HTTP (Remote — multi-client)

```python
if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8000)
```

## Logging — Critical for stdio

**Never write to stdout in a stdio server.** stdout is the JSON-RPC communication channel — printing to it corrupts the protocol.

```python
import sys

# ✅ Log to stderr
print("Debug info", file=sys.stderr)

# ✅ Use Python logging configured to stderr
import logging
logging.basicConfig(stream=sys.stderr)
logger = logging.getLogger(__name__)
logger.info("Server started")

# ❌ This breaks stdio transport
print("Debug info")
```

HTTP-based servers can use stdout safely.

## Lifespan (Setup / Teardown)

For servers that need setup (DB connections, API clients) and cleanup:

```python
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(server: FastMCP):
    # Setup
    db = await create_db_pool()
    server.state["db"] = db
    yield
    # Teardown
    await db.close()

mcp = FastMCP(name="MyServer", lifespan=lifespan)
```

## Error Handling

```python
from fastmcp.tools.tool import ToolError

@mcp.tool
def get_item(item_id: str) -> dict:
    """Get an item by ID."""
    item = db.get(item_id)
    if not item:
        raise ToolError(f"Item {item_id} not found")
    return item

# For servers exposed to untrusted clients:
mcp = FastMCP(name="MyServer", mask_error_details=True)
```

## Tag-Based Tool Filtering

Categorize tools and control visibility:

```python
@mcp.tool(tags={"admin"})
def delete_all_data() -> str:
    """Dangerous admin operation."""
    ...

@mcp.tool(tags={"public"})
def search(query: str) -> list[dict]:
    """Public search."""
    ...

# Only expose public tools
mcp.enable(tags={"public"}, only=True)

# Or hide admin tools
mcp.disable(tags={"admin"})
```

## pyproject.toml

```toml
[project]
name = "my-mcp-server"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "fastmcp>=2.0",
]

[project.scripts]
my-mcp-server = "my_server.server:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

## Process

### Step 1: Define Scope

- What domain does this server cover?
- List the initial tools it should expose
- Any resources or prompts needed?
- Who will use it? (Claude Desktop, Claude Code, remote clients)

### Step 2: Scaffold

1. `uv init` + `uv add fastmcp`
2. Create server file with `FastMCP` instance
3. Add first tool
4. Test: `uv run server.py`

### Step 3: Build Out

Add tools one at a time using `/mcp-tool` skill. Test each before adding the next.

### Step 4: Configure Client

Add to `.claude/settings.json` (Claude Code) or `claude_desktop_config.json` (Desktop). Use absolute paths. Restart the client.

### Step 5: Document

Update `.claude/mcp-servers.md` with the new server and its tools.

## Checklist

Before marking complete:
- [ ] Server starts without errors
- [ ] No stdout logging in stdio mode (use stderr)
- [ ] All tools have clear docstrings
- [ ] All parameters have type annotations
- [ ] Error handling uses `ToolError`
- [ ] Client config uses absolute paths
- [ ] `.claude/mcp-servers.md` updated
- [ ] README documents available tools
- [ ] Tests pass
