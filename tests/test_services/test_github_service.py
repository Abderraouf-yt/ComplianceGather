"""Tests for GitHubService — PR evidence collection logic."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest
import requests

from src.services.github_service import GitHubService


class TestGitHubServiceCollectPREvidence:
    """Test collect_pr_evidence() per testing-requirements.md."""

    def setup_method(self) -> None:
        """Create service instance for each test."""
        self.svc = GitHubService(token="ghp_test_123")

    @patch.object(GitHubService, "_fetch_pr_reviews")
    @patch.object(GitHubService, "_fetch_merged_prs")
    def test_collect_with_approved_pr_returns_compliant(
        self,
        mock_fetch_prs: MagicMock,
        mock_fetch_reviews: MagicMock,
        mock_github_pr: dict,
        mock_github_review_approved: dict,
    ) -> None:
        """PR with an approving review should be marked compliant."""
        mock_fetch_prs.return_value = [mock_github_pr]
        mock_fetch_reviews.return_value = [mock_github_review_approved]

        items = self.svc.collect_pr_evidence("acme", "api", "comp-123")

        assert len(items) == 1
        assert items[0]["status"] == "compliant"
        assert items[0]["source"] == "github"
        assert items[0]["evidence_type"] == "pr_review"
        assert "alice" in items[0]["raw_data"]["reviewers"]

    @patch.object(GitHubService, "_fetch_pr_reviews")
    @patch.object(GitHubService, "_fetch_merged_prs")
    def test_collect_without_review_returns_non_compliant(
        self,
        mock_fetch_prs: MagicMock,
        mock_fetch_reviews: MagicMock,
        mock_github_pr: dict,
    ) -> None:
        """PR merged without any approving review is non-compliant."""
        mock_fetch_prs.return_value = [mock_github_pr]
        mock_fetch_reviews.return_value = []  # No reviews at all

        items = self.svc.collect_pr_evidence("acme", "api", "comp-123")

        assert len(items) == 1
        assert items[0]["status"] == "non_compliant"
        assert "NO REVIEW" in items[0]["title"]

    @patch.object(GitHubService, "_fetch_pr_reviews")
    @patch.object(GitHubService, "_fetch_merged_prs")
    def test_collect_with_only_comment_review_returns_non_compliant(
        self,
        mock_fetch_prs: MagicMock,
        mock_fetch_reviews: MagicMock,
        mock_github_pr: dict,
        mock_github_review_commented: dict,
    ) -> None:
        """PR with only COMMENTED reviews (no APPROVED) is non-compliant."""
        mock_fetch_prs.return_value = [mock_github_pr]
        mock_fetch_reviews.return_value = [mock_github_review_commented]

        items = self.svc.collect_pr_evidence("acme", "api", "comp-123")

        assert len(items) == 1
        assert items[0]["status"] == "non_compliant"

    @patch.object(GitHubService, "_fetch_merged_prs")
    def test_collect_no_merged_prs_returns_empty(
        self, mock_fetch_prs: MagicMock
    ) -> None:
        """No merged PRs should return an empty list."""
        mock_fetch_prs.return_value = []

        items = self.svc.collect_pr_evidence("acme", "api", "comp-123")

        assert items == []

    @patch.object(GitHubService, "_fetch_pr_reviews")
    @patch.object(GitHubService, "_fetch_merged_prs")
    def test_collect_sets_correct_company_id(
        self,
        mock_fetch_prs: MagicMock,
        mock_fetch_reviews: MagicMock,
        mock_github_pr: dict,
        mock_github_review_approved: dict,
    ) -> None:
        """Evidence items should be tagged with the correct company_id."""
        mock_fetch_prs.return_value = [mock_github_pr]
        mock_fetch_reviews.return_value = [mock_github_review_approved]

        items = self.svc.collect_pr_evidence("acme", "api", "my-company-uuid")

        assert items[0]["company_id"] == "my-company-uuid"


class TestGitHubServiceFetchMergedPRs:
    """Test _fetch_merged_prs private helper."""

    def setup_method(self) -> None:
        self.svc = GitHubService(token="ghp_test_123")

    @patch("src.services.github_service.requests.get")
    def test_fetch_filters_to_merged_only(self, mock_get: MagicMock) -> None:
        """Should filter out closed-but-not-merged PRs."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {"number": 1, "merged_at": "2026-01-01T00:00:00Z"},  # merged
            {"number": 2, "merged_at": None},  # closed, not merged
        ]
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        result = self.svc._fetch_merged_prs("acme", "api", 30)

        assert len(result) == 1
        assert result[0]["number"] == 1

    @patch("src.services.github_service.requests.get")
    def test_fetch_raises_on_api_error(self, mock_get: MagicMock) -> None:
        """Should propagate HTTP errors from GitHub API."""
        mock_get.side_effect = requests.RequestException("503 Service Unavailable")

        with pytest.raises(requests.RequestException):
            self.svc._fetch_merged_prs("acme", "api", 30)


class TestGitHubServiceFetchReviews:
    """Test _fetch_pr_reviews private helper."""

    def setup_method(self) -> None:
        self.svc = GitHubService(token="ghp_test_123")

    @patch("src.services.github_service.requests.get")
    def test_fetch_reviews_returns_list(self, mock_get: MagicMock) -> None:
        """Should return review list on success."""
        mock_response = MagicMock()
        mock_response.json.return_value = [
            {"state": "APPROVED", "user": {"login": "alice"}},
        ]
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        reviews = self.svc._fetch_pr_reviews("acme", "api", 42)

        assert len(reviews) == 1
        assert reviews[0]["state"] == "APPROVED"

    @patch("src.services.github_service.requests.get")
    def test_fetch_reviews_returns_empty_on_error(self, mock_get: MagicMock) -> None:
        """Should gracefully return [] on API failure (no crash)."""
        mock_get.side_effect = requests.RequestException("timeout")

        reviews = self.svc._fetch_pr_reviews("acme", "api", 42)

        assert reviews == []
