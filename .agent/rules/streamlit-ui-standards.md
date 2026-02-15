# Rule: Streamlit UI Standards

**Purpose:** Enforce consistent, accessible UI patterns across all Streamlit apps

**Applies To:** All `.py` files using `streamlit`

---

## Page Configuration (Always First)

```python
import streamlit as st

st.set_page_config(
    page_title="AppName — Page",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)
```

---

## Layout Patterns

### Dashboard Layout

```python
# Sidebar for navigation / filters
with st.sidebar:
    st.title("🚀 AppName")
    page = st.radio("Navigate", ["Dashboard", "Settings", "Help"])

# Main content area
st.title("Dashboard")

# KPI row
col1, col2, col3 = st.columns(3)
col1.metric("Revenue", "$12,400", "+8%")
col2.metric("Users", "342", "+12")
col3.metric("Uptime", "99.9%", "0%")

st.divider()

# Data section
tab1, tab2 = st.tabs(["📊 Chart", "📋 Table"])
with tab1:
    st.line_chart(data)
with tab2:
    st.dataframe(data, use_container_width=True)
```

### Form Pattern

```python
with st.form("create_item"):
    st.subheader("Create New Item")
    
    name = st.text_input("Name *", max_chars=100)
    description = st.text_area("Description", max_chars=500)
    price = st.number_input("Price ($)", min_value=0.01, step=0.01)
    tags = st.multiselect("Tags", ["widget", "premium", "sale"])
    
    submitted = st.form_submit_button("Create", type="primary")
    
    if submitted:
        if not name.strip():
            st.error("❌ Name is required")
        else:
            # Call API / service
            result = create_item(name=name, description=description, price=price, tags=tags)
            st.success(f"✅ Created: {result['id']}")
            st.rerun()
```

---

## Feedback Patterns

```python
# Success
st.success("✅ Item created successfully")

# Error
st.error("❌ Failed to save. Please try again.")

# Warning
st.warning("⚠️ This action cannot be undone")

# Info
st.info("ℹ️ Processing may take a few seconds")

# Loading
with st.spinner("Saving..."):
    result = long_running_operation()
```

---

## Session State Management

```python
# Initialize state
if "items" not in st.session_state:
    st.session_state.items = []

if "current_user" not in st.session_state:
    st.session_state.current_user = None

# Use state
st.session_state.items.append(new_item)
```

---

## Accessibility Checklist

- [ ] All inputs have visible labels (not just placeholders)
- [ ] Color is not the only indicator of state (use icons ✅ ❌ ⚠️)
- [ ] Forms use `st.form()` for logical grouping
- [ ] Error messages are specific and actionable
- [ ] Interactive elements have descriptive `help` tooltips
- [ ] Tables use `use_container_width=True` for responsive design

---

## Performance

```python
# Cache expensive data loads
@st.cache_data(ttl=300)  # 5-minute TTL
def load_items(user_id: str) -> list[dict]:
    return supabase.table("items").select("*").eq("user_id", user_id).execute().data

# Cache resource connections
@st.cache_resource
def get_supabase_client():
    return create_client(SUPABASE_URL, SUPABASE_KEY)
```
