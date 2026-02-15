# Rule: MVP Focus for 24-Hour Builds

**Purpose:** Enforce MVP discipline during rapid development sprints

**Priority:** Critical (enforced on all features)

---

## Core Principle

Build only what's necessary for the first paying customer. Everything else is post-MVP.

---

## MVP Feature Checklist

Before implementing any feature, ask:

1. **Does this directly solve the core problem?**
   - If no → Defer to v2
   
2. **Is this required for the first paying customer?**
   - If no → Defer to v2
   
3. **If removed, does the MVP still function?**
   - If yes → Not MVP-critical

---

## MVP vs Non-MVP Examples

### Authentication

**MVP:**
- ✅ Email + password signup/login
- ✅ Basic JWT token authentication
- ✅ Password reset via email

**Non-MVP (defer to v2):**
- ❌ OAuth (Google, GitHub, Twitter)
- ❌ Two-factor authentication
- ❌ Session management across devices
- ❌ "Remember me" functionality

### Database Schema

**MVP:**
- ✅ Essential tables only (users, core entities)
- ✅ Required fields only
- ✅ Basic indexes on frequently queried columns

**Non-MVP:**
- ❌ Audit tables (created_by, updated_by, deleted_at)
- ❌ Complex relationships for future features
- ❌ Optimization indexes (wait for profiling data)
- ❌ Full-text search fields

### UI/UX

**MVP:**
- ✅ Functional forms with validation
- ✅ Clear error messages
- ✅ Basic responsive layout

**Non-MVP:**
- ❌ Custom animations
- ❌ Dark mode
- ❌ Keyboard shortcuts
- ❌ Advanced filtering/sorting (start with basic)

### Third-Party Integrations

**MVP:**
- ✅ ONE integration to prove concept
- ✅ Manual fallback if integration fails

**Non-MVP:**
- ❌ Multiple provider options (Stripe + PayPal)
- ❌ Advanced features (webhooks for non-critical events)
- ❌ Rate limiting optimization (start simple)

---

## Time Budget Enforcement

### Feature Development Time Limits

| Feature Type | Maximum Time | If Exceeding |
|--------------|--------------|--------------|
| Basic CRUD | 2 hours | Split into smaller pieces |
| API Integration | 3 hours | Use simpler approach or mock |
| UI Page | 2 hours | Use Streamlit defaults, no custom CSS |
| Complex Logic | 4 hours | Simplify algorithm or defer |

### Signs You're Over-Engineering

- Implementing "what if" scenarios that haven't happened yet
- Building abstraction layers for <3 implementations
- Optimizing before measuring performance
- Adding features "users might want" without validation

---

## MVP Implementation Guidelines

### Authentication

```python
# ✅ MVP: Simple email/password
class UserCreate(BaseModel):
    email: EmailStr
    password: str

@app.post('/api/v1/signup')
async def signup(user: UserCreate):
    hashed = bcrypt.hashpw(user.password.encode(), bcrypt.gensalt())
    user_id = await db.users.insert({
        'email': user.email,
        'password_hash': hashed
    })
    return {'id': user_id}
```

```python
# ❌ Non-MVP: Complex OAuth flow
@app.get('/auth/google')
async def google_oauth():
    # 50+ lines of OAuth implementation
    # Defer to v2
```

### Database Operations

```python
# ✅ MVP: Direct Supabase queries
result = await supabase.table('items').insert({
    'name': name,
    'user_id': user_id
}).execute()
```

```python
# ❌ Non-MVP: Complex ORM with relationships
class Item(Base):
    __tablename__ = 'items'
    id = Column(UUID, primary_key=True)
    user = relationship('User', back_populates='items')
    tags = relationship('Tag', secondary=item_tags)
    # Defer complex ORM to v2
```

### UI Components

```python
# ✅ MVP: Streamlit defaults
st.text_input('Name')
st.button('Submit')
```

```python
# ❌ Non-MVP: Custom React components
<CustomInput
    theme="dark"
    animated={true}
    autoComplete={true}
    suggestions={autocompleteData}
/>
# Defer to v2
```

---

## Post-MVP Backlog

Track deferred features in `docs/backlog.md`:

```markdown
# Post-MVP Backlog

## v2 Features (After First 10 Customers)
- OAuth integration (Google, GitHub)
- Dark mode UI
- Advanced filtering

## v3 Features (After $5k MRR)
- Two-factor authentication
- Mobile app
- API rate limiting

## Future (Nice-to-Have)
- Keyboard shortcuts
- Export to Excel
- Collaboration features
```

---

## Exception Process

If a feature seems non-MVP but you believe it's critical:

1. Write justification in 2-3 sentences
2. Estimate time to implement
3. Ask: "Would first customer pay without this?"
4. If answer is yes, defer it

**Example:**
> Feature: Export to PDF
> Justification: Users expect downloadable reports
> Time: 4 hours
> Would they pay without it? Yes, they can screenshot or print page.
> Decision: DEFER to v2

---

## Enforcement

Antigravity agents will:
- Question features not in core MVP scope
- Suggest simpler alternatives
- Warn when implementation time exceeds budget
- Propose deferring non-critical features

When agents suggest simplification, default to accepting their advice.
