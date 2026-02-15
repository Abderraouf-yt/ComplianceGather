"""Evidence storage service — Supabase CRUD for evidence_items.

Uses lazy imports so the module can be loaded in test environments
without `supabase` installed — tests mock the client entirely.
"""

from __future__ import annotations

import logging
from typing import Any

logger = logging.getLogger(__name__)


def _get_client() -> Any:
    """Create Supabase client from settings (lazy import)."""
    from supabase import create_client  # noqa: delayed to stay testable

    from src.config import settings

    return create_client(settings.supabase_url, settings.supabase_key)


class EvidenceService:
    """
    Data-access layer for the evidence_items table.

    Follows supabase-data-access.md patterns: parameterized queries,
    error handling, and RLS-aware design.
    """

    def __init__(self, client: Any | None = None) -> None:
        self._client = client

    @property
    def client(self) -> Any:
        """Lazy-init Supabase client."""
        if self._client is None:
            self._client = _get_client()
        return self._client

    def insert_many(self, items: list[dict]) -> list[dict]:
        """
        Bulk-insert evidence items.

        Args:
            items: List of evidence-item dicts (matching evidence_items columns).

        Returns:
            Inserted rows with generated IDs.
        """
        if not items:
            return []

        result = self.client.table("evidence_items").insert(items).execute()
        if not result.data:
            logger.error("Bulk insert returned no data for %d items", len(items))
            return []

        logger.info("Inserted %d evidence items", len(result.data))
        return result.data

    def list_by_company(
        self,
        company_id: str,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict], int]:
        """
        Fetch paginated evidence for a company.

        Returns:
            Tuple of (items, total_count).
        """
        query = (
            self.client.table("evidence_items")
            .select("*", count="exact")
            .eq("company_id", company_id)
            .order("collected_at", desc=True)
            .range(offset, offset + limit - 1)
        )
        result = query.execute()
        return result.data or [], result.count or 0

    def count_by_status(self, company_id: str) -> dict[str, int]:
        """
        Get compliant vs non-compliant counts for a company.

        Returns:
            Dict like {"compliant": 12, "non_compliant": 3, ...}.
        """
        result = (
            self.client.table("evidence_items")
            .select("status")
            .eq("company_id", company_id)
            .execute()
        )
        counts: dict[str, int] = {
            "compliant": 0,
            "non_compliant": 0,
            "pending": 0,
            "error": 0,
        }
        for row in result.data or []:
            status = row.get("status", "pending")
            counts[status] = counts.get(status, 0) + 1
        return counts
