# Rule: Testing Requirements

**Purpose:** Enforce minimum test coverage and quality standards

**Applies To:** All Python source code in `src/`

---

## Minimum Requirements

| Metric | Threshold |
|--------|-----------|
| Line coverage | ≥ 80% |
| Branch coverage | ≥ 70% |
| Critical paths | 100% |
| API endpoints | 100% (happy + error paths) |

---

## Test File Structure

```
tests/
├── conftest.py              # Shared fixtures
├── test_services/
│   ├── test_deepseek.py     # DeepSeek service tests
│   └── test_items.py        # Item service tests
├── test_api/
│   ├── test_items_api.py    # Item endpoint tests
│   └── test_auth_api.py     # Auth endpoint tests
└── test_utils/
    └── test_validators.py   # Utility function tests
```

---

## Fixture Patterns

```python
# conftest.py
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock

@pytest.fixture
def client():
    """FastAPI test client."""
    from src.main import app
    return TestClient(app)

@pytest.fixture
def mock_supabase(monkeypatch):
    """Mock Supabase client for isolated tests."""
    mock = AsyncMock()
    monkeypatch.setattr("src.services.items.supabase", mock)
    return mock

@pytest.fixture
def sample_item():
    """Reusable test item data."""
    return {
        "id": "test-uuid-1234",
        "name": "Test Widget",
        "description": "A test item",
        "price": 29.99,
        "tags": ["test"],
        "user_id": "user-uuid-5678",
        "created_at": "2026-01-01T00:00:00Z",
    }

@pytest.fixture
def auth_headers():
    """Valid auth headers for authenticated requests."""
    return {"Authorization": "Bearer test_token_valid"}
```

---

## Test Naming Convention

```python
def test_<action>_<scenario>_<expected_result>():
    """Docstring explains the business rule being tested."""

# Examples:
def test_create_item_with_valid_data_returns_201():
def test_create_item_with_empty_name_returns_422():
def test_get_item_by_other_user_returns_403():
def test_delete_nonexistent_item_returns_404():
```

---

## Running Tests

```bash
# Run all tests with coverage
pytest --cov=src --cov-report=term-missing

# Run specific test file
pytest tests/test_api/test_items_api.py -v

# Run tests matching keyword
pytest -k "create_item" -v

# Generate HTML coverage report
pytest --cov=src --cov-report=html
open htmlcov/index.html
```

---

## What to Test (Checklist)

**For every API endpoint:**
- [ ] Happy path (valid input → expected output)
- [ ] Missing required fields → 422
- [ ] Invalid data types → 422
- [ ] Unauthorized access → 401
- [ ] Forbidden access (wrong user) → 403
- [ ] Resource not found → 404
- [ ] Duplicate resource → 409
- [ ] Server error handling → 500

**For every service function:**
- [ ] Normal operation returns expected result
- [ ] Edge cases (empty input, boundary values)
- [ ] External service failures are caught gracefully
- [ ] Retry logic works as expected
