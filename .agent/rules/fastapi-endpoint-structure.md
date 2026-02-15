# Rule: FastAPI Endpoint Structure

**Purpose:** Standardize API endpoint implementation

**Applies To:** All FastAPI route handlers

---

## Template Structure

```python
from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel, ConfigDict, field_validator, EmailStr, Field
import logging

logger = logging.getLogger(__name__)

# ========================================
# 1. REQUEST/RESPONSE MODELS
# ========================================

class CreateItemRequest(BaseModel):
    """Request model for creating item."""
    
    name: str = Field(..., min_length=1, max_length=100, description="Item name")
    description: str | None = Field(None, max_length=500)
    price: float = Field(..., gt=0, description="Price in USD")
    tags: list[str] = Field(default_factory=list, max_length=10)
    
    @field_validator('name')
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        """Validate name is not just whitespace."""
        if not v.strip():
            raise ValueError('Name cannot be empty or whitespace')
        return v.strip()
    
    @field_validator('tags')
    @classmethod
    def tags_lowercase(cls, v: list[str]) -> list[str]:
        """Convert tags to lowercase."""
        return [tag.lower().strip() for tag in v]
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "name": "Premium Widget",
                "description": "A high-quality widget",
                "price": 29.99,
                "tags": ["widget", "premium"]
            }]
        }
    )

class ItemResponse(BaseModel):
    """Response model for item operations."""
    
    id: str
    name: str
    description: str | None
    price: float
    tags: list[str]
    created_at: str
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [{
                "id": "uuid-1234-5678",
                "name": "Premium Widget",
                "description": "A high-quality widget",
                "price": 29.99,
                "tags": ["widget", "premium"],
                "created_at": "2026-02-15T20:00:00Z"
            }]
        }
    )

# ========================================
# 2. ENDPOINT IMPLEMENTATION
# ========================================

@app.post(
    '/api/v1/items',
    response_model=ItemResponse,
    status_code=201,
    tags=['Items'],
    summary="Create new item",
    description="Create a new item with validation and persistence"
)
async def create_item(
    request: CreateItemRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    """
    Create a new item.
    
    This endpoint:
    - Validates input data
    - Checks for duplicates
    - Persists to database
    - Sends notification email
    - Returns created item
    
    Args:
        request: Item creation payload
        background_tasks: Queue for async tasks
        current_user: Authenticated user from JWT token
    
    Returns:
        ItemResponse: Created item with ID and timestamp
    
    Raises:
        HTTPException:
            - 400: Invalid input or duplicate item
            - 401: Invalid/missing authentication token
            - 500: Database or internal server error
    """
    try:
        # ========================================
        # 3. INPUT VALIDATION (already done by Pydantic)
        # ========================================
        
        # ========================================
        # 4. BUSINESS LOGIC
        # ========================================
        
        # Check for duplicates
        existing = await ItemService.get_by_name(request.name, current_user.id)
        if existing:
            raise HTTPException(
                status_code=400,
                detail=f"Item with name '{request.name}' already exists"
            )
        
        # Create item
        item = await ItemService.create(
            user_id=current_user.id,
            data=request.model_dump()
        )
        
        # ========================================
        # 5. BACKGROUND TASKS
        # ========================================
        
        background_tasks.add_task(
            send_notification_email,
            email=current_user.email,
            subject="Item Created",
            message=f"Your item '{item['name']}' has been created successfully."
        )
        
        background_tasks.add_task(
            log_analytics_event,
            user_id=current_user.id,
            event_type="item_created",
            metadata={"item_id": item['id']}
        )
        
        # ========================================
        # 6. RESPONSE
        # ========================================
        
        logger.info(
            f"Item created successfully",
            extra={
                'user_id': current_user.id,
                'item_id': item['id'],
                'item_name': item['name']
            }
        )
        
        return ItemResponse(**item)
        
    # ========================================
    # 7. ERROR HANDLING
    # ========================================
    
    except HTTPException:
        raise
        
    except ValueError as e:
        logger.warning(
            f"Validation error: {str(e)}",
            extra={'user_id': current_user.id}
        )
        raise HTTPException(status_code=400, detail=str(e))
        
    except Exception as e:
        logger.error(
            f"Item creation failed: {str(e)}",
            extra={
                'user_id': current_user.id,
                'request_data': request.model_dump()
            },
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred. Please try again later."
        )
```

---

## Mandatory Elements Checklist

Every endpoint MUST include:

**1. Request/Response Models:**
- [ ] Pydantic models with type hints
- [ ] Field validation with `Field()` and `@field_validator`
- [ ] Example data in `json_schema_extra`
- [ ] Descriptive docstrings

**2. Endpoint Decorator:**
- [ ] Clear path (`/api/v1/resource`)
- [ ] `response_model` specified
- [ ] Appropriate `status_code` (201 for create, 200 for read, 204 for delete)
- [ ] `tags` for OpenAPI grouping
- [ ] `summary` and `description` for documentation

**3. Error Handling:**
- [ ] Try-except block wrapping business logic
- [ ] Specific exception types caught
- [ ] Appropriate HTTP status codes
- [ ] User-friendly error messages (no stack traces)
- [ ] Logging with context

**4. Security:**
- [ ] Authentication required (`Depends(get_current_user)`)
- [ ] Input validation (Pydantic models)
- [ ] SQL injection prevented (parameterized queries)

---

## Common Patterns

### GET by ID
```python
@app.get('/api/v1/items/{item_id}', response_model=ItemResponse)
async def get_item(
    item_id: str,
    current_user: User = Depends(get_current_user)
):
    item = await ItemService.get_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item['user_id'] != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return ItemResponse(**item)
```

### DELETE
```python
@app.delete('/api/v1/items/{item_id}', status_code=204)
async def delete_item(
    item_id: str,
    current_user: User = Depends(get_current_user)
):
    item = await ItemService.get_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Item not found")
    if item['user_id'] != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    await ItemService.delete(item_id)
    return None
```

---

## HTTP Status Codes

| Code | Meaning | When to Use |
|------|---------|-------------|
| 200 | OK | Successful GET, PATCH, PUT |
| 201 | Created | Successful POST (resource created) |
| 204 | No Content | Successful DELETE (no response body) |
| 400 | Bad Request | Invalid input, validation failure |
| 401 | Unauthorized | Missing/invalid authentication |
| 403 | Forbidden | Authenticated but not authorized |
| 404 | Not Found | Resource doesn't exist |
| 409 | Conflict | Duplicate resource |
| 422 | Unprocessable Entity | Pydantic validation failure (automatic) |
| 500 | Internal Server Error | Unexpected server error |
