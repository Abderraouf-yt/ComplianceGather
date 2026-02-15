"""ComplianceGather — Streamlit Dashboard.

Run: streamlit run src/dashboard.py
"""

from __future__ import annotations

import requests
import streamlit as st

# ================================================================
# Page Config (always first)
# ================================================================

st.set_page_config(
    page_title="ComplianceGather — SOC 2 Dashboard",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE = "http://localhost:8000/api/v1"

# ================================================================
# Session State
# ================================================================

if "company_id" not in st.session_state:
    st.session_state.company_id = ""
if "last_sync" not in st.session_state:
    st.session_state.last_sync = None

# ================================================================
# Sidebar
# ================================================================

with st.sidebar:
    st.title("🛡️ ComplianceGather")
    st.caption("Automated SOC 2 Evidence Collection")
    st.divider()

    st.subheader("⚙️ Settings")
    company_id = st.text_input(
        "Company ID",
        value=st.session_state.company_id,
        placeholder="Enter your company UUID",
        help="Your company UUID from Supabase",
    )
    st.session_state.company_id = company_id

    github_owner = st.text_input(
        "GitHub Org / User",
        placeholder="e.g. acme-corp",
        help="GitHub organization or username to scan",
    )
    github_repo = st.text_input(
        "Repository",
        placeholder="e.g. backend-api",
        help="Repository name to collect evidence from",
    )

    st.divider()
    st.markdown(
        "**Pricing:** $499/month  \n"
        "vs $15k/year competitors"
    )

# ================================================================
# Main Content
# ================================================================

st.title("🛡️ Compliance Status")

# ----------------------------------------------------------------
# KPI Row
# ----------------------------------------------------------------

col1, col2, col3 = st.columns(3)

# Fetch evidence to compute KPIs
evidence_items: list[dict] = []
if company_id:
    try:
        resp = requests.get(
            f"{API_BASE}/evidence/{company_id}",
            params={"limit": 200},
            timeout=5,
        )
        if resp.status_code == 200:
            data = resp.json()
            evidence_items = data.get("items", [])
    except requests.ConnectionError:
        st.warning("⚠️ Cannot connect to API. Start the backend: `uvicorn src.main:app`")

compliant = sum(1 for e in evidence_items if e.get("status") == "compliant")
non_compliant = sum(1 for e in evidence_items if e.get("status") == "non_compliant")
total = len(evidence_items)

# Compliance rate determines Green/Red status
compliance_rate = (compliant / total * 100) if total > 0 else 0
status_emoji = "🟢" if compliance_rate >= 80 else "🔴" if total > 0 else "⚪"

col1.metric(
    f"{status_emoji} Compliance Rate",
    f"{compliance_rate:.0f}%",
    f"{compliant}/{total} passing",
)
col2.metric("✅ Compliant", compliant)
col3.metric("❌ Non-Compliant", non_compliant)

st.divider()

# ----------------------------------------------------------------
# Sync Button
# ----------------------------------------------------------------

st.subheader("📥 Collect Evidence")

sync_col1, sync_col2 = st.columns([3, 1])

with sync_col1:
    if not company_id or not github_owner or not github_repo:
        st.info("ℹ️ Fill in Company ID, GitHub Org, and Repository in the sidebar to sync.")

with sync_col2:
    sync_disabled = not (company_id and github_owner and github_repo)
    if st.button(
        "🔄 Sync GitHub",
        type="primary",
        disabled=sync_disabled,
        use_container_width=True,
    ):
        with st.spinner("Collecting evidence from GitHub..."):
            try:
                resp = requests.post(
                    f"{API_BASE}/collect/github",
                    json={
                        "owner": github_owner,
                        "repo": github_repo,
                        "company_id": company_id,
                    },
                    timeout=30,
                )

                if resp.status_code == 201:
                    result = resp.json()
                    st.success(
                        f"✅ Collected {result['collected']} items — "
                        f"{result['compliant']} compliant, "
                        f"{result['non_compliant']} non-compliant"
                    )
                    st.rerun()
                else:
                    error_detail = resp.json().get("detail", resp.text)
                    st.error(f"❌ Collection failed: {error_detail}")

            except requests.ConnectionError:
                st.error("❌ Cannot connect to API. Is the backend running?")
            except Exception as exc:
                st.error(f"❌ Error: {exc}")

st.divider()

# ----------------------------------------------------------------
# Evidence Table
# ----------------------------------------------------------------

st.subheader("📋 Evidence Items")

if evidence_items:
    tab1, tab2 = st.tabs(["📊 All Evidence", "🔴 Non-Compliant Only"])

    with tab1:
        # Display as a styled dataframe
        display_data = []
        for item in evidence_items:
            status = item.get("status", "unknown")
            status_icon = {
                "compliant": "✅",
                "non_compliant": "❌",
                "pending": "⏳",
                "error": "⚠️",
            }.get(status, "❓")

            display_data.append({
                "Status": f"{status_icon} {status}",
                "Source": item.get("source", ""),
                "Type": item.get("evidence_type", ""),
                "Title": item.get("title", ""),
                "Collected": item.get("collected_at", "")[:10],
            })

        st.dataframe(display_data, use_container_width=True, hide_index=True)

    with tab2:
        nc_items = [
            item for item in evidence_items
            if item.get("status") == "non_compliant"
        ]
        if nc_items:
            for item in nc_items:
                with st.expander(f"❌ {item.get('title', 'Untitled')}", expanded=True):
                    raw = item.get("raw_data", {})
                    st.markdown(f"**PR:** [{raw.get('pr_title', '')}]({raw.get('pr_url', '')})")
                    st.markdown(f"**Author:** @{raw.get('author', 'unknown')}")
                    st.markdown(f"**Merged:** {raw.get('merged_at', 'N/A')}")
                    st.markdown(f"**Approvals:** {raw.get('approval_count', 0)}")
                    st.warning(
                        "⚠️ This PR was merged without an approving code review. "
                        "This violates SOC 2 CC8.1 (Change Management)."
                    )
        else:
            st.success("🎉 No non-compliant items found!")

else:
    if company_id:
        st.info("ℹ️ No evidence collected yet. Click **Sync GitHub** to start.")
    else:
        st.info("ℹ️ Enter your Company ID in the sidebar to get started.")
