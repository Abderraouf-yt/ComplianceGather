"""ComplianceGather — FastAPI application entry point."""

from __future__ import annotations

import logging

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.config import settings
from src.models import (
    CollectGitHubRequest,
    CollectGitHubResponse,
    EvidenceItemResponse,
    EvidenceListResponse,
    HealthResponse,
)
from src.services.evidence_service import EvidenceService
from src.services.github_service import GitHubService

logging.basicConfig(
    level=logging.DEBUG if settings.debug else logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ================================================================
# App Setup
# ================================================================

app = FastAPI(
    title="ComplianceGather API",
    description="Automated SOC 2 compliance evidence collection",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],  # Streamlit default
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================================================================
# Health Check
# ================================================================

@app.get(
    "/api/v1/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health check",
)
async def health_check() -> HealthResponse:
    """Return service health status."""
    return HealthResponse()


# ================================================================
# GitHub Evidence Collection
# ================================================================

@app.post(
    "/api/v1/collect/github",
    response_model=CollectGitHubResponse,
    status_code=201,
    tags=["Collection"],
    summary="Collect GitHub PR evidence",
    description=(
        "Fetches recent merged PRs from a GitHub repository, checks each "
        "for at least one approving review, and stores the evidence in Supabase."
    ),
)
async def collect_github_evidence(request: CollectGitHubRequest) -> CollectGitHubResponse:
    """
    Trigger GitHub evidence collection for a repository.

    This endpoint:
    - Connects to GitHub API via PAT from settings
    - Fetches recently merged pull requests
    - Checks each for code review approval (SOC 2 CC8.1)
    - Stores evidence items in Supabase
    - Returns collection summary

    Args:
        request: Owner, repo, and company_id.

    Returns:
        CollectGitHubResponse with counts and stored items.

    Raises:
        HTTPException:
            - 400: Missing GitHub token in config
            - 502: GitHub API unreachable
            - 500: Internal error
    """
    try:
        # Validate GitHub token is configured
        if not settings.github_token:
            raise HTTPException(
                status_code=400,
                detail=(
                    "GitHub token not configured. "
                    "Set GITHUB_TOKEN in your .env file."
                ),
            )

        # 1) Collect evidence from GitHub
        github_svc = GitHubService(token=settings.github_token)
        evidence_items = github_svc.collect_pr_evidence(
            owner=request.owner,
            repo=request.repo,
            company_id=request.company_id,
        )

        if not evidence_items:
            return CollectGitHubResponse(
                collected=0, compliant=0, non_compliant=0, items=[]
            )

        # 2) Store in Supabase
        evidence_svc = EvidenceService()
        stored = evidence_svc.insert_many(evidence_items)

        # 3) Build response
        compliant_count = sum(1 for e in stored if e["status"] == "compliant")
        non_compliant_count = sum(1 for e in stored if e["status"] == "non_compliant")

        logger.info(
            "GitHub collection complete: %d items (%d compliant, %d non-compliant)",
            len(stored),
            compliant_count,
            non_compliant_count,
        )

        return CollectGitHubResponse(
            collected=len(stored),
            compliant=compliant_count,
            non_compliant=non_compliant_count,
            items=[EvidenceItemResponse(**item) for item in stored],
        )

    except HTTPException:
        raise

    except Exception as exc:
        logger.error("GitHub collection failed: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Evidence collection failed. Check logs for details.",
        )


# ================================================================
# Evidence List
# ================================================================

@app.get(
    "/api/v1/evidence/{company_id}",
    response_model=EvidenceListResponse,
    tags=["Evidence"],
    summary="List evidence items for a company",
)
async def list_evidence(
    company_id: str,
    limit: int = 50,
    offset: int = 0,
) -> EvidenceListResponse:
    """
    Fetch paginated evidence items for a company.

    Args:
        company_id: UUID of the company.
        limit: Max items to return (default 50).
        offset: Pagination offset (default 0).

    Returns:
        EvidenceListResponse with items and total count.
    """
    try:
        evidence_svc = EvidenceService()
        items, total = evidence_svc.list_by_company(company_id, limit, offset)
        return EvidenceListResponse(
            items=[EvidenceItemResponse(**item) for item in items],
            total=total,
        )

    except Exception as exc:
        logger.error("Failed to list evidence: %s", exc, exc_info=True)
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve evidence. Please try again.",
        )
