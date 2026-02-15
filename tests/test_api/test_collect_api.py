"""Tests for the /api/v1/collect/github and /api/v1/evidence endpoints."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest


class TestHealthEndpoint:
    """GET /api/v1/health."""

    def test_health_returns_200(self, client) -> None:
        """Health check should return ok status."""
        resp = client.get("/api/v1/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert data["version"] == "0.1.0"


class TestCollectGitHubEndpoint:
    """POST /api/v1/collect/github."""

    @patch("src.main.EvidenceService")
    @patch("src.main.GitHubService")
    def test_collect_with_valid_data_returns_201(
        self,
        mock_gh_cls: MagicMock,
        mock_ev_cls: MagicMock,
        client,
        sample_evidence_item: dict,
    ) -> None:
        """Valid request should return 201 with collection summary."""
        # Mock GitHubService.collect_pr_evidence
        mock_gh = MagicMock()
        mock_gh.collect_pr_evidence.return_value = [
            {k: v for k, v in sample_evidence_item.items() if k not in ("id", "created_at")}
        ]
        mock_gh_cls.return_value = mock_gh

        # Mock EvidenceService.insert_many
        mock_ev = MagicMock()
        mock_ev.insert_many.return_value = [sample_evidence_item]
        mock_ev_cls.return_value = mock_ev

        resp = client.post("/api/v1/collect/github", json={
            "owner": "acme",
            "repo": "api",
            "company_id": "comp-uuid-1234",
        })

        assert resp.status_code == 201
        data = resp.json()
        assert data["collected"] == 1
        assert data["compliant"] == 1
        assert data["non_compliant"] == 0

    def test_collect_missing_owner_returns_422(self, client) -> None:
        """Missing required field should return 422."""
        resp = client.post("/api/v1/collect/github", json={
            "repo": "api",
            "company_id": "comp-uuid-1234",
        })
        assert resp.status_code == 422

    def test_collect_missing_repo_returns_422(self, client) -> None:
        """Missing repo field should return 422."""
        resp = client.post("/api/v1/collect/github", json={
            "owner": "acme",
            "company_id": "comp-uuid-1234",
        })
        assert resp.status_code == 422

    def test_collect_missing_company_id_returns_422(self, client) -> None:
        """Missing company_id should return 422."""
        resp = client.post("/api/v1/collect/github", json={
            "owner": "acme",
            "repo": "api",
        })
        assert resp.status_code == 422

    @patch("src.main.settings")
    def test_collect_without_github_token_returns_400(
        self, mock_settings: MagicMock, client
    ) -> None:
        """Should return 400 if GITHUB_TOKEN is not set."""
        mock_settings.github_token = ""

        resp = client.post("/api/v1/collect/github", json={
            "owner": "acme",
            "repo": "api",
            "company_id": "comp-uuid-1234",
        })

        assert resp.status_code == 400
        assert "GitHub token" in resp.json()["detail"]

    @patch("src.main.EvidenceService")
    @patch("src.main.GitHubService")
    def test_collect_empty_repo_returns_zero_items(
        self, mock_gh_cls: MagicMock, mock_ev_cls: MagicMock, client
    ) -> None:
        """Repo with no merged PRs should return 0 collected."""
        mock_gh = MagicMock()
        mock_gh.collect_pr_evidence.return_value = []
        mock_gh_cls.return_value = mock_gh

        resp = client.post("/api/v1/collect/github", json={
            "owner": "acme",
            "repo": "empty-repo",
            "company_id": "comp-uuid-1234",
        })

        assert resp.status_code == 201
        assert resp.json()["collected"] == 0

    @patch("src.main.GitHubService")
    def test_collect_github_api_failure_returns_500(
        self, mock_gh_cls: MagicMock, client
    ) -> None:
        """GitHub API failure should return 500 with user-friendly message."""
        mock_gh = MagicMock()
        mock_gh.collect_pr_evidence.side_effect = Exception("GitHub API down")
        mock_gh_cls.return_value = mock_gh

        resp = client.post("/api/v1/collect/github", json={
            "owner": "acme",
            "repo": "api",
            "company_id": "comp-uuid-1234",
        })

        assert resp.status_code == 500
        assert "collection failed" in resp.json()["detail"].lower()


class TestListEvidenceEndpoint:
    """GET /api/v1/evidence/{company_id}."""

    @patch("src.main.EvidenceService")
    def test_list_evidence_returns_items(
        self,
        mock_ev_cls: MagicMock,
        client,
        sample_evidence_item: dict,
    ) -> None:
        """Should return evidence items for the company."""
        mock_ev = MagicMock()
        mock_ev.list_by_company.return_value = ([sample_evidence_item], 1)
        mock_ev_cls.return_value = mock_ev

        resp = client.get("/api/v1/evidence/comp-uuid-1234")

        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 1
        assert len(data["items"]) == 1

    @patch("src.main.EvidenceService")
    def test_list_evidence_empty_returns_empty_list(
        self, mock_ev_cls: MagicMock, client
    ) -> None:
        """Company with no evidence should return empty list."""
        mock_ev = MagicMock()
        mock_ev.list_by_company.return_value = ([], 0)
        mock_ev_cls.return_value = mock_ev

        resp = client.get("/api/v1/evidence/comp-uuid-1234")

        assert resp.status_code == 200
        assert resp.json()["total"] == 0
        assert resp.json()["items"] == []

    @patch("src.main.EvidenceService")
    def test_list_evidence_db_failure_returns_500(
        self, mock_ev_cls: MagicMock, client
    ) -> None:
        """Database error should return 500."""
        mock_ev = MagicMock()
        mock_ev.list_by_company.side_effect = Exception("DB connection lost")
        mock_ev_cls.return_value = mock_ev

        resp = client.get("/api/v1/evidence/comp-uuid-1234")

        assert resp.status_code == 500
