"""Shared test fixtures following testing-requirements.md."""

from __future__ import annotations

import sys
from types import ModuleType
from unittest.mock import MagicMock, patch

import pytest
from fastapi.testclient import TestClient


# -----------------------------------------------------------------
# Mock the `supabase` package at the system level so evidence_service
# can be imported even when the supabase SDK isn't installed.
# -----------------------------------------------------------------
_fake_supabase = ModuleType("supabase")
_fake_supabase.create_client = MagicMock(return_value=MagicMock())  # type: ignore[attr-defined]
_fake_supabase.Client = MagicMock  # type: ignore[attr-defined]
sys.modules.setdefault("supabase", _fake_supabase)


@pytest.fixture
def client():
    """FastAPI test client with mocked settings."""
    with patch("src.config.settings") as mock_settings:
        mock_settings.github_token = "ghp_test_token_123"
        mock_settings.supabase_url = "https://test.supabase.co"
        mock_settings.supabase_key = "test_key"
        mock_settings.debug = True
        mock_settings.deepseek_api_url = "https://test.api"
        mock_settings.deepseek_default_model = "DeepSeek-V3"
        mock_settings.deepseek_timeout = 10
        mock_settings.deepseek_max_retries = 1
        mock_settings.github_default_org = "test-org"
        mock_settings.app_name = "ComplianceGather"

        from src.main import app

        yield TestClient(app)


@pytest.fixture
def sample_evidence_item() -> dict:
    """Reusable evidence item matching the evidence_items schema."""
    return {
        "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "company_id": "comp-uuid-1234",
        "source": "github",
        "evidence_type": "pr_review",
        "title": "PR #42: Add auth middleware — reviewed by @alice",
        "status": "compliant",
        "raw_data": {
            "pr_number": 42,
            "pr_title": "Add auth middleware",
            "pr_url": "https://github.com/acme/api/pull/42",
            "merged_at": "2026-02-15T12:00:00Z",
            "author": "bob",
            "reviewers": ["alice"],
            "approval_count": 1,
        },
        "collected_at": "2026-02-16T00:00:00Z",
        "created_at": "2026-02-16T00:00:00Z",
    }


@pytest.fixture
def sample_non_compliant_item() -> dict:
    """Evidence item that failed review check."""
    return {
        "id": "bad-uuid-0001",
        "company_id": "comp-uuid-1234",
        "source": "github",
        "evidence_type": "pr_review",
        "title": "PR #99: Hotfix deploy — NO REVIEW",
        "status": "non_compliant",
        "raw_data": {
            "pr_number": 99,
            "pr_title": "Hotfix deploy",
            "pr_url": "https://github.com/acme/api/pull/99",
            "merged_at": "2026-02-15T23:00:00Z",
            "author": "charlie",
            "reviewers": [],
            "approval_count": 0,
        },
        "collected_at": "2026-02-16T00:00:00Z",
        "created_at": "2026-02-16T00:00:00Z",
    }


@pytest.fixture
def mock_github_pr() -> dict:
    """Minimal GitHub PR API response shape."""
    return {
        "number": 42,
        "title": "Add auth middleware",
        "html_url": "https://github.com/acme/api/pull/42",
        "merged_at": "2026-02-15T12:00:00Z",
        "user": {"login": "bob"},
        "state": "closed",
    }


@pytest.fixture
def mock_github_review_approved() -> dict:
    """GitHub review API response: approved."""
    return {
        "state": "APPROVED",
        "user": {"login": "alice"},
    }


@pytest.fixture
def mock_github_review_commented() -> dict:
    """GitHub review API response: commented (not an approval)."""
    return {
        "state": "COMMENTED",
        "user": {"login": "dave"},
    }
