# Authentication & Authorization

> Patterns for auth in backend services. Opinionated, security-first defaults.

## This Project

| Setting | Value |
|---------|-------|
| Auth mechanism | {JWT / sessions / API keys} |
| Token library | {python-jose / PyJWT} |
| Password hashing | {argon2-cffi / bcrypt} |
| OAuth provider | {none / Auth0 / Clerk / WorkOS} |
| Access token TTL | {15 min} |
| Refresh token TTL | {14 days} |
| Auth middleware | {src/infra/middleware/auth.py} |
| Public paths | {/auth/login, /auth/register, /health} |
| Rate limiter | {slowapi / custom} |

---

## Playbook

### Decision Tree

Start here when adding auth to a service:

```
Auth mechanism?
├── API consumed by SPAs/mobile → JWT (access + refresh tokens)
├── Traditional server-rendered web app → Server-side sessions
├── Machine-to-machine / internal services → API keys or mTLS
└── Third-party integrations → OAuth 2.1 with PKCE

Authorization model?
├── Simple roles (admin, editor, viewer) → RBAC
├── Complex rules (ownership, time-based, conditional) → RBAC + ABAC hybrid
└── Multi-tenant → RBAC + tenant isolation

Implement OAuth yourself?
├── You control all clients → Yes, implement internally
└── Social login / SSO / compliance burden → Use a provider (Auth0, Clerk, WorkOS)
```

## Token Architecture

### Access + Refresh Token Flow

```
Client                        Server
  │                              │
  ├─── POST /auth/login ────────►│  Validate credentials
  │                              │  Generate access token (15-60 min)
  │                              │  Generate refresh token (7-14 days)
  │◄── Set-Cookie: refresh ──────┤  Return access token in body
  │◄── { access_token } ─────────┤
  │                              │
  ├─── GET /api/data ────────────►│  Validate access token
  │    Authorization: Bearer AT   │
  │◄── { data } ─────────────────┤
  │                              │
  ├─── POST /auth/refresh ───────►│  Validate refresh token
  │    Cookie: refresh=RT         │  Rotate: issue new RT, invalidate old
  │◄── Set-Cookie: new_refresh ──┤  Return new access token
  │◄── { access_token } ─────────┤
```

### Token Rules

- **Access tokens**: Short-lived (15-60 min). Stateless JWT. Contain user_id, email, roles. Never store sensitive data — JWTs are Base64, not encrypted.
- **Refresh tokens**: Long-lived (7-14 days). Opaque string or JWT. Stored in HttpOnly cookie. Rotate on every use — if a refresh token is replayed, revoke the entire session.
- **Never store tokens in localStorage/sessionStorage.** XSS = full compromise. Use HttpOnly cookies.
- **24-hour single tokens** are acceptable for internal tools where UX trumps security, but prefer the two-token pattern for anything user-facing.

### Token Storage

| Context | Store access token | Store refresh token |
|---------|-------------------|-------------------|
| SPA | Memory (JS variable) | HttpOnly cookie |
| Mobile | Secure enclave / Keychain | Secure enclave / Keychain |
| Server-to-server | Environment variable | N/A (use API keys) |
| BFF pattern | Server-side only | Server-side only |

### Revocation

- **Logout**: Revoke refresh token immediately. Access token expires naturally (short TTL).
- **Urgent revocation** (compromised account): Blacklist access token in Redis/cache with TTL matching remaining expiry. Short access token TTL limits the window.
- **Stateless tradeoff**: If you don't blacklist access tokens, accept that logout isn't instant — it takes effect when the access token expires. For most apps, 15-minute window is acceptable.

## Password Handling

### Hashing

- **New systems**: Use **Argon2id** — memory-hard, resists GPU/ASIC attacks. Config: `m=65536` (64MB), `t=3` iterations, `p=1` parallelism.
- **Existing systems on bcrypt**: Acceptable if cost factor is 13+ (~250ms per hash). No need to migrate unless you have a reason.
- **Never**: MD5, SHA-256 alone, PBKDF2, or any scheme without salting.

### Password Requirements

```
Minimum 12 characters
At least: 1 uppercase, 1 lowercase, 1 digit, 1 special character
```

Check against common password lists (Have I Been Pwned API or a local top-10k list). Reject passwords that match the user's email or name.

### Password Reset Flow

```
1. User submits email to /auth/forgot-password
2. Generate cryptographically random token (32+ bytes)
3. Hash token (SHA-256) before storing in DB — never store plaintext
4. Send reset link with plaintext token to user's email
5. Set 1-hour expiry on the token
6. On reset: hash submitted token, compare to stored hash
7. Single-use: delete token after successful reset
8. Always return success ("If an account exists, we sent a link")
   — prevents email enumeration
```

## Authorization

### Route Protection

**Default deny** — every endpoint is protected unless explicitly marked public.

```python
# FastAPI pattern: middleware + dependency injection
# Middleware handles token validation globally
# Dependencies handle permission checks per-route

# Public endpoints — explicitly listed in middleware
PUBLIC_PATHS = [
    "/auth/login",
    "/auth/register",
    "/auth/forgot-password",
    "/auth/reset-password",
    "/health",
]

# Protected endpoint with role check
@router.get("/admin/users")
async def list_users(admin: User = Depends(require_admin)):
    ...

# Protected endpoint (any authenticated user)
@router.get("/me")
async def get_profile(user: User = Depends(require_user)):
    ...
```

### RBAC Structure

Start simple. Add complexity only when roles can't express what you need.

```python
# Simple: boolean flags on user model
class User:
    is_admin: bool

# Medium: role enum
class Role(Enum):
    VIEWER = "viewer"
    EDITOR = "editor"
    ADMIN = "admin"

# Complex: permission-based with role-to-permission mapping
ROLE_PERMISSIONS = {
    "viewer": {"read"},
    "editor": {"read", "write"},
    "admin": {"read", "write", "delete", "manage_users"},
}
```

### Data-Level Authorization

Route-level auth answers "can this user call this endpoint?" Data-level auth answers "can this user access this specific resource?"

```python
# Always scope queries to the authenticated user
async def get_document(doc_id: str, user: User = Depends(require_user)):
    doc = await dao.get_document(doc_id)
    if doc.owner_id != user.id:
        raise AuthorizationException("Not authorized to access this document")
    return doc

# Or better — filter at the query level
async def get_documents(user: User = Depends(require_user)):
    return await dao.get_documents_for_user(user.id)
```

**Never** trust resource ownership from the client. Always verify server-side.

## User Context

Use **contextvars** (Python) or equivalent async-safe thread-local pattern to make the authenticated user available throughout the request without passing it through every function call.

```python
# Set in middleware after token validation
_current_user: ContextVar[RequestContext | None] = ContextVar("current_user", default=None)

def get_current_user() -> RequestContext | None:
    return _current_user.get()

def require_current_user() -> RequestContext:
    user = _current_user.get()
    if user is None:
        raise AuthenticationException("Not authenticated")
    return user
```

**Rules**:
- Set context in middleware, read anywhere downstream
- Never set context outside of middleware
- Context is automatically isolated per async task
- Cache validated user data (10-min TTL with sliding window) to avoid DB lookups on every request

## Security Checklist

### Cookie Configuration

```python
response.set_cookie(
    key="refresh_token",
    value=token,
    httponly=True,      # Blocks JavaScript access (XSS protection)
    secure=True,        # HTTPS only (set False for local dev only)
    samesite="lax",     # CSRF protection (use "strict" for sensitive cookies)
    max_age=86400 * 14, # 14 days
    path="/auth",       # Scope to auth endpoints only
)
```

### Rate Limiting

| Endpoint | Unauthenticated | Authenticated |
|----------|----------------|--------------|
| `/auth/login` | 3-5/min per IP | 5-10/min |
| `/auth/register` | 3/min per IP | N/A |
| `/auth/forgot-password` | 3/min per IP | N/A |
| `/auth/reset-password` | 3/min per IP | N/A |
| `/auth/refresh` | 10/min per IP | 20/min |
| General API | 60/min per IP | 120/min |

### Account Lockout

- Lock after **5 failed login attempts**
- Lockout duration: **30 minutes** (auto-unlock)
- Reset counter on successful login
- Log all lockout events

> For error message safety patterns (preventing enumeration, timing attacks), see `error-handling.md`.

> For CORS and CSRF configuration, see `security.md`.

## Multi-Tenancy

If the system is multi-tenant:

- **Embed `tenant_id` in the JWT** — validate on every request
- **Never accept `tenant_id` from request params** — always source from the authenticated session/token
- **Scope all queries** — `WHERE tenant_id = :tenant_id` on every data access query, or use row-level security (RLS)
- **Validate tenant membership** — confirm the authenticated user belongs to the claimed tenant before any data access

## Anti-Patterns

| Don't | Do Instead |
|-------|-----------|
| Store tokens in localStorage | HttpOnly cookies or in-memory |
| Single long-lived token (days) | Short access token + refresh token rotation |
| Trust client-provided user ID or tenant ID | Always derive from the validated token |
| Return different errors for "user not found" vs "wrong password" | Generic "Invalid credentials" for both |
| Skip rate limiting on auth endpoints | Rate limit aggressively (3-5/min) |
| Store plaintext reset/invite tokens | Hash before storing (SHA-256) |
| Validate JWT signature only | Also check exp, iss, aud, and that user still exists |
| Swallow auth exceptions silently | Log server-side, return safe error to client |
| Roll your own crypto | Use established libraries (python-jose, bcrypt, argon2-cffi) |
| Same JWT secret across environments | Unique secrets per environment, 32+ chars minimum |
