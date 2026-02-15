---
description: Safe production deployment with pre/post checks
---

# Deploy to Production

Safe deployment workflow with rollback plan.

## Steps

### 1. Pre-Flight Checks

// turbo
```bash
pytest tests/ -v --cov=src --cov-fail-under=80
```

### 2. Check for Secrets
// turbo
```bash
git diff --cached --name-only | xargs grep -l "sk_\|password\s*=" 2>/dev/null || echo "No secrets found ✅"
```

### 3. Review Changes
```bash
git log --oneline main..HEAD
git diff --stat main..HEAD
```

### 4. Update Version
```
Bump version in pyproject.toml.
Update CHANGELOG.md with new entries.
```

### 5. Build & Validate
// turbo
```bash
python -m py_compile src/main.py
```

### 6. Push to Production
```bash
git add -A
git commit -m "release: vX.Y.Z"
git tag vX.Y.Z
git push origin main --tags
```

### 7. Post-Deploy Verification
```
Within 5 minutes of deploy:
- [ ] Home page loads
- [ ] Login/signup works
- [ ] Core feature works end-to-end
- [ ] No new errors in logs
- [ ] API health check returns 200
```

### 8. Rollback Plan
```
If critical issues found:
1. git revert HEAD
2. git push origin main
3. Verify rollback successful
4. Create docs/postmortem/ entry
```

### 9. Notify
```
Post deployment summary:
- What was deployed
- Any breaking changes
- Migration steps for users (if any)
```
