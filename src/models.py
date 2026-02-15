"""Pydantic request/response models for the ComplianceGather API."""

from __future__ import annotations

from datetime import datetime, timezone

from pydantic import BaseModel, ConfigDict, Field


# ============================================================
# Evidence Models
# ============================================================

class EvidenceItemResponse(BaseModel):
    """Single evidence item returned by the API."""

    id: str
    company_id: str
    source: str = Field(..., description="Integration source: github, aws, linear, manual")
    evidence_type: str = Field(..., description="Type: pr_review, branch_protection, etc.")
    title: str
    status: str = Field(..., description="compliant | non_compliant | pending | error")
    raw_data: dict = Field(default_factory=dict)
    collected_at: str
    created_at: str

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
                "company_id": "comp-uuid-1234",
                "source": "github",
                "evidence_type": "pr_review",
                "title": "PR #42: Add authentication middleware — reviewed by @alice",
                "status": "compliant",
                "raw_data": {"pr_number": 42, "reviewers": ["alice"]},
                "collected_at": "2026-02-16T00:00:00Z",
                "created_at": "2026-02-16T00:00:00Z",
            }]
        }
    )


class CollectGitHubRequest(BaseModel):
    """Request body for triggering GitHub evidence collection."""

    owner: str = Field(..., min_length=1, max_length=100, description="GitHub org or user")
    repo: str = Field(..., min_length=1, max_length=100, description="Repository name")
    company_id: str = Field(..., min_length=1, description="Company UUID to tag evidence with")

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "owner": "acme-corp",
                "repo": "backend-api",
                "company_id": "comp-uuid-1234",
            }]
        }
    )


class CollectGitHubResponse(BaseModel):
    """Response from a GitHub collection run."""

    collected: int = Field(..., description="Number of evidence items collected")
    compliant: int = Field(..., description="Number of compliant items")
    non_compliant: int = Field(..., description="Number of non-compliant items")
    items: list[EvidenceItemResponse] = Field(default_factory=list)

    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "collected": 5,
                "compliant": 4,
                "non_compliant": 1,
                "items": [],
            }]
        }
    )


class EvidenceListResponse(BaseModel):
    """Paginated list of evidence items."""

    items: list[EvidenceItemResponse] = Field(default_factory=list)
    total: int = 0


# ============================================================
# Health / Status
# ============================================================

class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "ok"
    version: str = "0.1.0"
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
