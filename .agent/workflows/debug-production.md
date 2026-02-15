---
description: Systematic debugging workflow for production issues
---

# Debug Production Issues

Systematic approach to diagnose and fix production bugs.

## Steps

### 1. Reproduce the Issue
```
Gather:
- Error message (exact text)
- Steps to reproduce
- Expected vs actual behavior
- Environment (browser, OS, user type)
```

### 2. Check Logs
```bash
# Check application logs
# Look for: timestamps around the reported time, error level entries, stack traces
```

### 3. Isolate the Layer
```
Determine which layer is failing:
- Frontend (UI rendering, JS errors)
- API (endpoint returning wrong status/data)
- Database (query failing, missing data)
- External service (DeepSeek, Stripe timeout)
```

### 4. Write a Failing Test
```bash
# Create a test that reproduces the bug BEFORE fixing it
# This prevents regression
pytest tests/test_bug_ISSUE_NUMBER.py -v
```

### 5. Fix the Root Cause
```
Apply the minimal fix. Do NOT refactor unrelated code during a hotfix.
Follow .agent/rules/security-checklist.md if the fix touches auth or data.
```

// turbo
### 6. Run Full Test Suite
```bash
pytest tests/ -v --cov=src
```

### 7. Deploy Fix
```bash
git add -A
git commit -m "fix: DESCRIPTION (closes #ISSUE)"
git push origin main
```

### 8. Verify Fix in Production
```
Confirm the original reproduction steps no longer trigger the bug.
Check for side effects on adjacent features.
```

### 9. Post-Mortem (5 min)
```
Document in docs/postmortem/:
- What broke
- Why it broke
- How it was fixed
- How to prevent it in the future
```
