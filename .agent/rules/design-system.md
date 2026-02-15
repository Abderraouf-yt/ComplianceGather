# Rule: Design System

**Purpose:** Enforce consistent UI/UX and accessibility standards (WCAG 2.1 AA)

**Applies To:** All user-facing interfaces (Streamlit, HTML, CSS)

---

## Color Palette

### Dark Mode (Default)

| Token | Value | Usage |
|-------|-------|-------|
| `--bg-primary` | `#0f0f0f` | Page background |
| `--bg-surface` | `#1a1a2e` | Cards, panels |
| `--bg-elevated` | `#16213e` | Modals, dropdowns |
| `--text-primary` | `#eaeaea` | Body text |
| `--text-secondary` | `#a0a0b0` | Labels, captions |
| `--accent` | `#7c3aed` | Buttons, links, focus rings |
| `--accent-hover` | `#6d28d9` | Hover states |
| `--success` | `#22c55e` | Success indicators |
| `--warning` | `#f59e0b` | Warning indicators |
| `--error` | `#ef4444` | Error indicators |

### Light Mode

| Token | Value | Usage |
|-------|-------|-------|
| `--bg-primary` | `#ffffff` | Page background |
| `--bg-surface` | `#f8fafc` | Cards, panels |
| `--text-primary` | `#1e293b` | Body text |
| `--accent` | `#7c3aed` | Same accent, both modes |

---

## Typography

```css
/* Use Inter from Google Fonts */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

body {
    font-family: 'Inter', system-ui, -apple-system, sans-serif;
    font-size: 16px;
    line-height: 1.6;
}

h1 { font-size: 2rem; font-weight: 700; }
h2 { font-size: 1.5rem; font-weight: 600; }
h3 { font-size: 1.25rem; font-weight: 600; }
```

---

## Spacing Scale

| Token | Value | Usage |
|-------|-------|-------|
| `--space-xs` | `4px` | Tight gaps |
| `--space-sm` | `8px` | Input padding |
| `--space-md` | `16px` | Card padding |
| `--space-lg` | `24px` | Section gaps |
| `--space-xl` | `32px` | Page margins |

---

## Accessibility (WCAG 2.1 AA)

### Contrast Ratios
- Normal text: ≥ 4.5:1 against background
- Large text (≥18px bold): ≥ 3:1
- Interactive elements: ≥ 3:1 against adjacent colors

### Focus Management
```css
/* Visible focus ring — never remove outline without replacement */
:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
}
```

### Checklist
- [ ] All images have `alt` text
- [ ] All form inputs have associated `<label>` elements
- [ ] Color is never the sole indicator of meaning (use icons)
- [ ] Interactive elements are keyboard-navigable
- [ ] Page has a single `<h1>` with logical heading hierarchy
- [ ] Touch targets are ≥ 44×44px on mobile
- [ ] Animations respect `prefers-reduced-motion`

---

## Responsive Breakpoints

| Breakpoint | Width | Target |
|------------|-------|--------|
| Mobile | `<640px` | Phones |
| Tablet | `640–1024px` | Tablets |
| Desktop | `>1024px` | Laptops/Desktops |

**Mobile-first:** Write base styles for mobile, then `@media (min-width:)` for larger screens.

---

## Component Patterns

### Buttons

```css
.btn-primary {
    background: var(--accent);
    color: #fff;
    padding: var(--space-sm) var(--space-md);
    border-radius: 8px;
    font-weight: 600;
    border: none;
    cursor: pointer;
    transition: background 0.2s ease;
}
.btn-primary:hover { background: var(--accent-hover); }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
```

### Cards

```css
.card {
    background: var(--bg-surface);
    border-radius: 12px;
    padding: var(--space-md);
    border: 1px solid rgba(255, 255, 255, 0.06);
    transition: transform 0.2s ease;
}
.card:hover { transform: translateY(-2px); }
```
