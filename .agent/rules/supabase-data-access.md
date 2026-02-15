# Rule: Supabase Data Access Patterns

**Purpose:** Standardize all database operations through Supabase client

**Applies To:** All data access code in `src/services/`

---

## Service Layer Template

```python
from supabase import create_client, Client
from pydantic_settings import BaseSettings
import logging

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    supabase_url: str
    supabase_key: str

    model_config = {"env_file": ".env"}


settings = Settings()
supabase: Client = create_client(settings.supabase_url, settings.supabase_key)
```

---

## CRUD Operations

### Create

```python
async def create_item(data: dict) -> dict:
    """Insert a new row and return it."""
    result = supabase.table("items").insert(data).execute()
    if not result.data:
        raise Exception("Insert failed")
    logger.info(f"Created item: {result.data[0]['id']}")
    return result.data[0]
```

### Read (Single)

```python
async def get_item(item_id: str) -> dict | None:
    """Fetch a single row by ID."""
    result = (
        supabase.table("items")
        .select("*")
        .eq("id", item_id)
        .single()
        .execute()
    )
    return result.data
```

### Read (List with Pagination)

```python
async def list_items(
    user_id: str,
    limit: int = 20,
    offset: int = 0,
    order_by: str = "created_at",
) -> list[dict]:
    """Fetch paginated list filtered by user."""
    result = (
        supabase.table("items")
        .select("*")
        .eq("user_id", user_id)
        .order(order_by, desc=True)
        .range(offset, offset + limit - 1)
        .execute()
    )
    return result.data or []
```

### Update

```python
async def update_item(item_id: str, data: dict) -> dict:
    """Update specific fields on an existing row."""
    result = (
        supabase.table("items")
        .update(data)
        .eq("id", item_id)
        .execute()
    )
    if not result.data:
        raise Exception(f"Update failed for {item_id}")
    return result.data[0]
```

### Delete

```python
async def delete_item(item_id: str) -> None:
    """Soft-delete or hard-delete a row."""
    supabase.table("items").delete().eq("id", item_id).execute()
    logger.info(f"Deleted item: {item_id}")
```

---

## Row-Level Security (RLS) Checklist

- [ ] RLS enabled on every table (`ALTER TABLE ... ENABLE ROW LEVEL SECURITY`)
- [ ] Policies restrict reads to owner: `auth.uid() = user_id`
- [ ] Policies restrict writes to owner
- [ ] Service key used only in trusted server-side code
- [ ] Anon key used in client-facing code (scoped by RLS)

---

## Error Handling

```python
from postgrest.exceptions import APIError

try:
    result = supabase.table("items").insert(data).execute()
except APIError as e:
    if "duplicate key" in str(e):
        raise HTTPException(status_code=409, detail="Item already exists")
    logger.error(f"Supabase error: {e}")
    raise HTTPException(status_code=500, detail="Database error")
```

---

## Migration Strategy

1. Design schema in Supabase Dashboard → SQL Editor
2. Export migration SQL to `docs/migrations/`
3. Track schema version in `docs/migrations/README.md`
4. Never modify production schema without a migration file
