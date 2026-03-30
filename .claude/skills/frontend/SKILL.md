---
name: frontend
description: Use when writing frontend code — React components, pages, hooks, forms, or styling. Covers component architecture, state management, accessibility, and performance patterns.
---

# Frontend Code

STARTER_CHARACTER = 🖼️

When starting, announce: "🖼️ Using FRONTEND skill — Writing frontend code"

## Pre-check

1. Read `agent_docs/index.md` for routing table
2. Read `agent_docs/architecture.md` for frontend structure — if it doesn't exist, ask the user about:
   - Framework (React, Next.js, Vue, etc.)
   - Styling approach (Tailwind, CSS modules, styled-components)
   - State management (Context, Zustand, Redux, etc.)
   - Component library (shadcn/ui, MUI, custom)
   - File organization conventions
3. **Read 2-3 existing components** to match the patterns in practice

If no agent_docs exist, proceed with best practices and document decisions for the user.

## Component Architecture

### Composition Over Inheritance

Build UIs by composing small, focused components:

```tsx
// ✅ Composed — each piece is reusable
<Card>
  <CardHeader>
    <CardTitle>{title}</CardTitle>
  </CardHeader>
  <CardContent>{children}</CardContent>
</Card>

// ❌ Monolithic — props explosion
<Card title={title} subtitle={subtitle} icon={icon} actions={actions} footer={footer} />
```

### Component Types

| Type | Purpose | Example |
|------|---------|---------|
| **Page** | Route-level, data fetching, layout | `app/dashboard/page.tsx` |
| **Feature** | Business logic, state, composes UI | `components/order-form.tsx` |
| **UI** | Presentation only, props in/render out | `components/ui/button.tsx` |
| **Layout** | Structural wrapper | `components/layouts/sidebar.tsx` |

### File Organization

Match the project's convention. Common pattern:

```
components/
  ui/              # Reusable UI primitives (button, input, card)
  features/        # Feature-specific components (order-form, user-profile)
  layouts/         # Layout wrappers
hooks/             # Custom hooks
lib/               # Utilities, helpers
types/             # Shared TypeScript types
```

## State Management

### Local State First

Start with `useState`. Only reach for global state when multiple unrelated components need the same data:

```tsx
// ✅ Local state — simple, contained
const [isOpen, setIsOpen] = useState(false)

// Context/Zustand — only when truly shared
// (auth state, theme, cart across pages)
```

### Custom Hooks for Reusable Logic

Extract repeated stateful logic into hooks:

```tsx
function useToggle(initial = false) {
  const [value, setValue] = useState(initial)
  const toggle = useCallback(() => setValue(v => !v), [])
  return [value, toggle] as const
}

function useDebounce<T>(value: T, delay: number): T {
  const [debounced, setDebounced] = useState(value)
  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delay)
    return () => clearTimeout(timer)
  }, [value, delay])
  return debounced
}
```

## Form Patterns

### Controlled Components with Validation

```tsx
interface FormData {
  name: string
  email: string
}

function CreateUserForm({ onSubmit }: { onSubmit: (data: FormData) => void }) {
  const [data, setData] = useState<FormData>({ name: "", email: "" })
  const [errors, setErrors] = useState<Partial<Record<keyof FormData, string>>>({})

  const validate = (): boolean => {
    const newErrors: typeof errors = {}
    if (!data.name.trim()) newErrors.name = "Name is required"
    if (!data.email.includes("@")) newErrors.email = "Valid email required"
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = (e: FormEvent) => {
    e.preventDefault()
    if (validate()) onSubmit(data)
  }

  return (
    <form onSubmit={handleSubmit}>
      {/* form fields */}
    </form>
  )
}
```

For complex forms, check if the project uses a form library (react-hook-form, formik) and match that pattern.

## Performance

### Avoid Unnecessary Re-renders

- **`useMemo`** for expensive computations
- **`useCallback`** for callbacks passed to memoized children
- **`React.memo`** for components that receive stable props

Don't memoize everything — only when you've identified a performance issue or the computation is genuinely expensive.

### Lazy Loading

Split large features into lazy-loaded chunks:

```tsx
const AdminPanel = lazy(() => import("./admin-panel"))

function App() {
  return (
    <Suspense fallback={<Spinner />}>
      <AdminPanel />
    </Suspense>
  )
}
```

### List Virtualization

For lists with 100+ items, use virtualization (`@tanstack/react-virtual`).

## Accessibility

Every component should be keyboard-navigable and screen-reader friendly:

- **Semantic HTML**: Use `<button>`, `<nav>`, `<main>`, `<form>` — not `<div onClick>`
- **Labels**: Every input needs a `<label>` or `aria-label`
- **Focus management**: Modal opens → focus first input. Modal closes → focus trigger.
- **ARIA only when needed**: If semantic HTML handles it, don't add redundant ARIA attributes

## Process

### Step 1: Understand the UI

- What does the user see?
- What interactions are there?
- What data does it need?
- Where does it fit in the existing page/component tree?

### Step 2: Match Existing Patterns

Read existing components. Match:
- File naming and location
- Styling approach
- Component library usage
- Import patterns
- TypeScript interface conventions

### Step 3: Build

1. Start with the static structure (HTML/JSX)
2. Add interactivity (state, handlers)
3. Wire up data (props, API calls, context)
4. Style it (match project's styling approach)
5. Add accessibility (labels, keyboard, focus)

### Step 4: Test

Frontend tests are typically:
- **Component tests** — render and assert output (React Testing Library)
- **Visual QA** — use `/qa-browser` skill for Playwright-based visual testing
- **Manual check** — view in browser, test interactions

## Checklist

Before marking complete:
- [ ] Component matches existing patterns in codebase
- [ ] Semantic HTML used (no `<div>` buttons)
- [ ] Accessible (labels, keyboard navigation)
- [ ] Responsive (works on mobile if applicable)
- [ ] No hardcoded strings that should be configurable
- [ ] Loading and error states handled
- [ ] Matches project styling approach
- [ ] TypeScript types defined (no `any`)
