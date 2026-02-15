---
description: Generate comprehensive test suites for existing code
---

# Test Coverage Workflow

Generate and improve test coverage for existing modules.

## Steps

### 1. Measure Current Coverage
// turbo
```bash
pytest --cov=src --cov-report=term-missing --cov-report=html
```

### 2. Identify Gaps
```
Review the coverage report:
- Open htmlcov/index.html for visual report
- Focus on files with < 80% coverage
- Prioritize: API endpoints > services > utilities
```

### 3. Generate Tests for Uncovered Code
```
For each uncovered function/endpoint, create tests covering:
- Happy path (valid input → expected output)
- Edge cases (empty input, boundary values, None)
- Error paths (invalid input, missing auth, not found)
- Follow naming: test_<action>_<scenario>_<expected>
```

### 4. Add Fixtures
```
Create shared fixtures in tests/conftest.py:
- Mock Supabase client
- Test user with auth headers
- Sample data objects
See .agent/rules/testing-requirements.md for patterns.
```

// turbo
### 5. Run Updated Suite
```bash
pytest tests/ -v --cov=src --cov-report=term-missing --cov-fail-under=80
```

### 6. Fix Any Failures
```
If new tests reveal bugs, fix the source code (not the tests).
Document any discovered issues in docs/tasks/.
```

// turbo
### 7. Final Coverage Check
```bash
pytest --cov=src --cov-report=term-missing
```

### 8. Commit
```bash
git add tests/
git commit -m "test: improve coverage to XX%"
```
