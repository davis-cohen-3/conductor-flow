# Security

> Application security beyond authentication. Covers input validation, injection prevention, headers, secrets, dependencies, and data exposure.
>
> For auth-specific security (tokens, passwords, session management), see `auth.md`.

## This Project

| Setting | Value |
|---------|-------|
| CORS origins env var | {CORS_ORIGINS} |
| Required env vars | {DB_PASSWORD, JWT_SECRET_KEY, API_KEY} |
| Security linters | {ruff --select S, bandit, semgrep} |
| Dependency scanner | {pip-audit} |
| Encryption library | {cryptography.fernet} |
| Encryption key env var | {ENCRYPTION_KEY} |

---

## Playbook

### Security Headers

Apply these on every response. Configure in middleware or reverse proxy:

```python
SECURITY_HEADERS = {
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Strict-Transport-Security": "max-age=63072000; includeSubDomains",  # 2 years
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self'",
}
```

| Header | Purpose |
|--------|---------|
| `X-Frame-Options: DENY` | Prevents clickjacking (page can't be framed) |
| `X-Content-Type-Options: nosniff` | Prevents MIME-type sniffing |
| `Strict-Transport-Security` | Forces HTTPS for all future requests |
| `Referrer-Policy` | Controls what referrer info leaks to other sites |
| `Content-Security-Policy` | Primary XSS defense — restricts what scripts/styles can load |

**CSP rollout**: Deploy in `Content-Security-Policy-Report-Only` mode first, monitor violations, then switch to enforcing once stable.

## CORS

### Configuration

Be as restrictive as possible. Explicit origin list, not wildcards:

```python
CORSMiddleware(
    allow_origins=[
        "https://app.example.com",
        "https://admin.example.com",
    ],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"],
)
```

For local development, add localhost origins separately. Use an env var so production never serves dev origins:

```python
origins = os.getenv("CORS_ORIGINS", "").split(",")
```

### Rules

- **Never** use `Access-Control-Allow-Origin: *` with `allow_credentials=True`
- **Never** reflect the request's Origin header without validating it against an allowlist
- **Never** allow the `null` origin (can be spoofed via sandboxed requests)
- Only allow the HTTP methods your API actually uses
- CORS is a **browser policy**, not a security boundary — server-side authorization is still required

## Input Validation

### Allowlist, Don't Denylist

Validate what input **should** look like, not what it **shouldn't**:

```python
# Good — allowlist: define what's valid
class CreateUserRequest(BaseModel):
    email: EmailStr
    name: str = Field(..., min_length=1, max_length=100, pattern=r"^[\w\s\-'.]+$")
    age: int = Field(..., ge=13, le=150)

# Bad — denylist: try to catch what's invalid
def validate_name(name):
    if "<script>" in name:  # Will miss infinite variations
        raise ValueError()
```

### Two Validation Layers

1. **Input validation (route layer)**: Shape, type, format. Use Pydantic models with `Field` constraints. Catches malformed data before it enters business logic.

2. **Business rule validation (manager layer)**: State-dependent rules. Requires database lookups, domain knowledge.

```python
# Route layer — is the data well-formed?
class TransferRequest(BaseModel):
    amount: Decimal = Field(..., gt=0, max_digits=10, decimal_places=2)
    to_account: str = Field(..., pattern=r"^[A-Z0-9]{8,20}$")

# Manager layer — is the operation allowed?
async def transfer(self, from_id: str, to_id: str, amount: Decimal):
    balance = await accounts_dao.get_balance(from_id)
    if balance < amount:
        raise ValidationException("Insufficient funds")
```

### Bounds on All Collections

Always enforce limits on list endpoints and array inputs:

```python
@router.get("/items")
async def list_items(
    limit: int = Query(default=20, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    ...
```

## SQL Injection Prevention

### Parameterized Queries Are Non-Negotiable

Every database query must use parameter binding. No exceptions.

```python
# Correct — parameterized
await conn.fetchrow("SELECT * FROM users WHERE email = $1", email)

# Correct — ORM (parameterizes automatically)
user = await User.objects.get(email=email)

# WRONG — string interpolation
await conn.fetchrow(f"SELECT * FROM users WHERE email = '{email}'")

# WRONG — string concatenation
query = "SELECT * FROM users WHERE email = '" + email + "'"
```

### ORM Gotchas

ORMs parameterize by default, but have unsafe escape hatches:

```python
# Safe — ORM handles parameterization
User.objects.filter(email=email)

# DANGEROUS — raw SQL bypasses ORM safety
User.objects.raw(f"SELECT * FROM users WHERE email = '{email}'")
# Use parameter binding instead:
User.objects.raw("SELECT * FROM users WHERE email = %s", [email])
```

### Enforcement

- Use static analysis to catch f-string SQL patterns (Semgrep, Bandit S608, custom linters)
- Confine all SQL to DAO classes — managers and routes never write queries directly
- Code review should flag any string interpolation near SQL

## Secrets Management

### Rules

- **Never commit secrets** to source control. No API keys, passwords, JWT secrets, or encryption keys in code.
- **Never log secrets.** Not in debug, not in error traces, not in request logs.
- **Validate at startup.** If a required secret is missing, fail fast with a clear error — don't start in a degraded state.

```python
# Validate required config on startup
REQUIRED_VARS = ["DB_PASSWORD", "JWT_SECRET_KEY", "API_KEY"]

def validate_config():
    missing = [v for v in REQUIRED_VARS if not os.getenv(v)]
    if missing:
        raise RuntimeError(f"Missing required environment variables: {', '.join(missing)}")
```

### Storage

| Environment | Method |
|-------------|--------|
| Local dev | `.env` file (gitignored), loaded via python-dotenv |
| CI/CD | GitHub Actions secrets or equivalent |
| Production | Secret manager (GCP Secret Manager, AWS Secrets Manager, HashiCorp Vault) |

### Encryption at Rest

Encrypt sensitive data (OAuth tokens, API credentials) before storing in the database:

```python
from cryptography.fernet import Fernet

def encrypt_token(plaintext: str) -> bytes:
    return get_fernet().encrypt(plaintext.encode())

def decrypt_token(ciphertext: bytes) -> str:
    return get_fernet().decrypt(ciphertext).decode()
```

Key loaded from environment, never hardcoded. Minimum 32 characters for symmetric keys.

### Rotation

- Rotate secrets on suspected compromise immediately
- JWT signing keys: unique per environment, 32+ characters minimum
- Database passwords: rotate periodically (60-day minimum cadence)
- Encryption keys: support key versioning so old data can still be decrypted during migration

## Request Size Limits

Protect against large payload attacks. Set limits at multiple layers:

```python
# Reverse proxy (nginx)
client_max_body_size 10m;

# Application level — per endpoint where relevant
MAX_PAYLOAD_SIZE = 100_000  # 100KB

@router.post("/webhooks/provider")
async def handle_webhook(request: Request):
    body = await request.body()
    if len(body) > MAX_PAYLOAD_SIZE:
        raise ValidationException("Payload too large")
```

Set limits per endpoint based on what's actually needed. A profile update endpoint doesn't need the same limit as a file upload endpoint.

## SSRF Prevention

When the backend fetches user-provided URLs (link previews, webhook delivery, file imports):

```python
import ipaddress

BLOCKED_NETWORKS = [
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("169.254.0.0/16"),  # Cloud metadata (AWS, GCP)
]

def is_safe_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    try:
        ip = ipaddress.ip_address(socket.gethostbyname(parsed.hostname))
        return not any(ip in network for network in BLOCKED_NETWORKS)
    except (socket.gaierror, ValueError):
        return False
```

**Rules:**
- Allowlist URL schemes (only `http` and `https`)
- Block private/internal IP ranges and cloud metadata endpoints
- Don't follow redirects automatically (they can redirect to internal IPs)
- Apply timeouts to prevent resource exhaustion

## Data Exposure Prevention

### Response Filtering

Use typed response models to control exactly what the client sees:

```python
# Response model — only these fields are returned
class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    created_at: datetime

# Never leaks password_hash, reset_token, internal flags
@router.get("/users/{user_id}", response_model=UserResponse)
async def get_user(user_id: str):
    user = await user_manager.get(user_id)
    return user
```

> For error response safety (what to log vs. return, what never appears in responses), see `error-handling.md`.

## Logging Security

### Never Log

- Passwords or password hashes
- API keys, tokens, signing keys
- Full credit card numbers, SSN
- Session tokens or JWTs
- Database connection strings

### Safe to Log

- User IDs, email addresses (for correlation)
- Request IDs (for tracing)
- HTTP method, path, status code, duration
- Operation names and outcomes
- Error types (not full messages from external libraries)

```python
# Good — identifies who and what without leaking secrets
app_logger.info(f"[AUTH] Login success - user_id={user.id}")

# Bad — leaks the token
app_logger.debug(f"Generated token: {jwt_token}")

# Bad — leaks credentials
app_logger.error(f"DB connection failed: postgresql://user:password@host/db")
```

## Dependency Security

### Supply Chain Defense

- **Pin versions** in lockfiles (`uv.lock`, `package-lock.json`). Never use floating ranges in production.
- **Scan regularly** — run `pip-audit`, Dependabot, or Snyk on every CI run
- **Review bot PRs** — don't auto-merge Dependabot PRs without review. Attackers have exploited auto-merge workflows.
- **Track known CVEs** — annotate pinned dependencies with known issues:

```toml
# pyproject.toml
dependencies = [
    "aiohttp>=3.11.18",   # CVE-2025-69223 fixed in 3.11.18
    "urllib3>=2.3.0",      # CVE-2025-50182 fixed in 2.3.0
]
```

> For CI security pipeline configuration, see `deployments.md`.

## Database Security

- **SSL/TLS in production** — always encrypt the connection:

```python
if os.getenv("ENVIRONMENT") == "production":
    ssl_context = ssl.create_default_context()
    pool_params["ssl"] = ssl_context
```

- **Connection timeouts** — set command timeout (e.g., 60s) to prevent runaway queries
- **Least-privilege credentials** — app database user should have only the permissions it needs (SELECT, INSERT, UPDATE, DELETE on its tables — not CREATE, DROP, or superuser)

## Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| `Access-Control-Allow-Origin: *` with credentials | Explicit origin allowlist |
| Denylist input validation (`if "<script>" in input`) | Allowlist validation (Pydantic models with constraints) |
| f-string SQL (`f"WHERE id = '{user_input}'"`) | Parameterized queries (`WHERE id = $1`, user_input) |
| Secrets in source code or git history | Environment variables (dev), secret manager (prod) |
| Stack traces in API responses | Generic error + request ID; full trace in server logs |
| Trust file extension for upload type | Validate content type, allowlist extensions, scan for malware |
| Auto-merge dependency bot PRs | Review all dependency updates; pin versions in lockfile |
| Log tokens, passwords, connection strings | Log user IDs, request IDs, operation outcomes |
| Global request size limit only | Per-endpoint limits based on actual need |
| Fetch any user-provided URL | Validate scheme, block private IPs, no auto-redirects |
