---
description: 24-hour feature sprint workflow from idea to deployment
---

# 24-Hour Feature Sprint

Build and ship a complete feature in under 24 hours.

## Steps

### 1. Define Scope (30 min)
```
Create a docs/tasks/FEATURE-NAME.md with:
- Problem statement (1-2 sentences)
- Success criteria (3-5 bullet points)
- Non-goals (what you will NOT build)
```

### 2. Design Data Model (30 min)
```
Write the Supabase migration SQL in docs/migrations/.
Create Pydantic request/response models in src/models/.
```

### 3. Build Backend (4 hours)
```bash
# Create service layer
# Follow .agent/rules/supabase-data-access.md
# Follow .agent/rules/fastapi-endpoint-structure.md
```

// turbo
### 4. Run Tests
```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

### 5. Build Frontend (4 hours)
```
Create Streamlit page following .agent/rules/streamlit-ui-standards.md.
Wire up to backend API endpoints.
```

### 6. Integration Test (1 hour)
```
Test complete user flow end-to-end.
Fix any issues found.
```

// turbo
### 7. Deploy
```bash
git add -A
git commit -m "feat: add FEATURE-NAME"
git push origin main
```

### 8. Verify Production (30 min)
```
Open production URL and test:
- Happy path works
- Error states show friendly messages
- Mobile layout is acceptable
```
