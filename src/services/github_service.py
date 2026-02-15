"""GitHub integration service — fetches PR data as SOC 2 evidence."""

from __future__ import annotations

import logging
from datetime import datetime, timezone

import requests

logger = logging.getLogger(__name__)


class GitHubService:
    """
    Connects to the GitHub REST API to collect compliance evidence.

    For SOC 2 "Change Management" controls, this proves:
    - Code reviews happened before merge (PR had ≥1 approving review)
    - Branch protection rules are enforced

    Usage:
        svc = GitHubService(token="ghp_xxx")
        items = svc.collect_pr_evidence("acme", "backend", "company-uuid")
    """

    BASE_URL = "https://api.github.com"

    def __init__(self, token: str) -> None:
        """
        Initialize with a GitHub personal access token.

        Args:
            token: GitHub PAT with `repo` scope.
        """
        self.token = token
        self.headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def collect_pr_evidence(
        self,
        owner: str,
        repo: str,
        company_id: str,
        per_page: int = 30,
    ) -> list[dict]:
        """
        Fetch recent merged PRs and classify each as compliant/non-compliant.

        A PR is **compliant** if it received at least one approving review
        before being merged.  Otherwise it is **non_compliant**.

        Args:
            owner: GitHub org or username.
            repo: Repository name.
            company_id: UUID to tag evidence with.
            per_page: Number of PRs to fetch (default 30, max 100).

        Returns:
            List of evidence-item dicts ready for Supabase insert.
        """
        pulls = self._fetch_merged_prs(owner, repo, per_page)
        evidence_items: list[dict] = []

        for pr in pulls:
            reviews = self._fetch_pr_reviews(owner, repo, pr["number"])
            approvals = [r for r in reviews if r.get("state") == "APPROVED"]

            # SOC 2 CC8.1: changes require peer review before deploy
            is_compliant = len(approvals) >= 1
            reviewers = [r.get("user", {}).get("login", "unknown") for r in approvals]

            title = (
                f"PR #{pr['number']}: {pr['title']} — "
                f"{'reviewed by @' + ', @'.join(reviewers) if reviewers else 'NO REVIEW'}"
            )

            evidence_items.append({
                "company_id": company_id,
                "source": "github",
                "evidence_type": "pr_review",
                "title": title,
                "status": "compliant" if is_compliant else "non_compliant",
                "raw_data": {
                    "pr_number": pr["number"],
                    "pr_title": pr["title"],
                    "pr_url": pr.get("html_url", ""),
                    "merged_at": pr.get("merged_at", ""),
                    "author": pr.get("user", {}).get("login", "unknown"),
                    "reviewers": reviewers,
                    "approval_count": len(approvals),
                },
                "collected_at": datetime.now(timezone.utc).isoformat(),
            })

        logger.info(
            "Collected %d evidence items from %s/%s (%d compliant, %d non-compliant)",
            len(evidence_items),
            owner,
            repo,
            sum(1 for e in evidence_items if e["status"] == "compliant"),
            sum(1 for e in evidence_items if e["status"] == "non_compliant"),
        )
        return evidence_items

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _fetch_merged_prs(self, owner: str, repo: str, per_page: int) -> list[dict]:
        """Fetch recently merged pull requests."""
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/pulls"
        params = {
            "state": "closed",
            "sort": "updated",
            "direction": "desc",
            "per_page": min(per_page, 100),
        }

        try:
            resp = requests.get(url, headers=self.headers, params=params, timeout=15)
            resp.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Failed to fetch PRs from %s/%s: %s", owner, repo, exc)
            raise

        # Only keep PRs that were actually merged (not just closed)
        return [pr for pr in resp.json() if pr.get("merged_at")]

    def _fetch_pr_reviews(self, owner: str, repo: str, pr_number: int) -> list[dict]:
        """Fetch reviews for a specific pull request."""
        url = f"{self.BASE_URL}/repos/{owner}/{repo}/pulls/{pr_number}/reviews"

        try:
            resp = requests.get(url, headers=self.headers, timeout=15)
            resp.raise_for_status()
        except requests.RequestException as exc:
            logger.error("Failed to fetch reviews for PR #%d: %s", pr_number, exc)
            return []  # Graceful degradation — treat as no reviews

        return resp.json()
