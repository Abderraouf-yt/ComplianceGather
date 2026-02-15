# Rule: Security Checklist

**Purpose:** Enforce security best practices before every deployment

**Applies To:** All code, configuration, and infrastructure

---

## Pre-Commit Checklist

Run before every `git push`:

### Secrets & Credentials
- [ ] No API keys, tokens, or passwords in source code
- [ ] All secrets in `.env` (which is in `.gitignore`)
- [ ] `.env.example` has placeholder values only
- [ ] No secrets in commit history (`git log --all -p | grep -i "sk_"`)

### Input Validation
- [ ] All user inputs validated with Pydantic models
- [ ] String fields have `max_length` constraints
- [ ] Numeric fields have `gt`/`lt`/`ge`/`le` bounds
- [ ] Email fields use `EmailStr` type
- [ ] File uploads checked for type and size

### SQL Injection Prevention
- [ ] Using Supabase client (parameterized by default)
- [ ] No raw SQL string concatenation
- [ ] No f-strings in database queries
- [ ] RPC functions use parameterized inputs

### Authentication & Authorization
- [ ] All non-public endpoints require `Depends(get_current_user)`
- [ ] JWT tokens have expiration (`exp` claim)
- [ ] Password hashing uses bcrypt (not MD5/SHA)
- [ ] Password reset tokens are single-use and time-limited

### Data Exposure
- [ ] Response models exclude sensitive fields (password hashes, internal IDs)
- [ ] Error messages don't expose stack traces or system info
- [ ] Logging doesn't include passwords, tokens, or PII
- [ ] Debug mode disabled in production (`DEBUG=False`)

### CORS & Headers
- [ ] CORS origins explicitly listed (not `*` in production)
- [ ] `Content-Security-Policy` header set
- [ ] `X-Content-Type-Options: nosniff` header set
- [ ] HTTPS enforced in production

### Rate Limiting
- [ ] Public endpoints have rate limits
- [ ] Login endpoint limited to prevent brute force
- [ ] API key endpoints have per-key quotas

---

## Supabase-Specific Security

- [ ] RLS enabled on all tables
- [ ] Service key NEVER exposed to client
- [ ] Anon key has minimal permissions
- [ ] Realtime subscriptions filtered by user
- [ ] Storage policies restrict file access by user

---

## Deployment Security

- [ ] Environment variables set in hosting platform (not in code)
- [ ] Production database has connection pooling
- [ ] Logs don't contain sensitive data
- [ ] Error tracking (Sentry etc.) filters PII
- [ ] Regular dependency updates (`pip audit`)

---

## Quick Audit Command

```bash
# Check for common secret patterns in codebase
grep -rn "sk_live\|sk_test\|password\s*=\s*['\"]" src/ --include="*.py"

# Check for hardcoded URLs that should be env vars
grep -rn "https://.*supabase\|https://.*stripe" src/ --include="*.py"

# Verify .gitignore covers secrets
cat .gitignore | grep -E "\.env|secret|key"
```
