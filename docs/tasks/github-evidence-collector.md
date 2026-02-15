# Feature: GitHub Evidence Collector

## Problem Statement
Startups spend 100+ hours manually screenshotting/exporting logs for SOC 2 audits. ComplianceGather automates evidence collection by connecting to their tools and pulling required evidence every 24 hours.

## Success Criteria
1. ✅ POST `/api/v1/collect/github` fetches PRs with review data from a GitHub repo
2. ✅ Evidence items are stored in Supabase with type, status, and raw JSON
3. ✅ Streamlit dashboard shows "Sync GitHub" button and evidence table
4. ✅ Non-compliant PRs (merged without review) are flagged Red
5. ✅ >80% test coverage on backend code

## Non-Goals (Deferred to v2)
- ❌ OAuth flow for GitHub login (use personal access token for MVP)
- ❌ Scheduled cron collection (manual trigger only for MVP)
- ❌ AWS CloudTrail integration (mocked placeholder only)
- ❌ Multi-org / team management
- ❌ Export to PDF / audit report generation
