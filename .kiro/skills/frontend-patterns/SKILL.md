---
name: "Frontend Patterns"
version: "1.0.0"
description: "Component architecture, state management, performance, accessibility — React/Next.js focus"
tags:
  - frontend
  - react
  - nextjs
  - performance
  - accessibility
---

# Frontend Patterns

## Kiedy używać
Przy pracy z frontendem webowym. Aktywuj ten skill gdy:
- Tworzysz komponenty React/Next.js
- Projektujesz state management
- Optymalizujesz wydajność (Core Web Vitals)
- Implementujesz dostępność (accessibility)
- Pracujesz z formularzami, routingiem, data fetching

## Instrukcje
1. **Component design**: małe, reużywalne komponenty, composition over inheritance
2. **State management**: local state (useState) → context → external store (Zustand/Redux) — eskaluj gdy potrzeba
3. **Performance**: React.memo dla kosztownych komponentów, useMemo/useCallback z rozwagą, lazy loading
4. **Server Components**: domyślnie Server Components (Next.js App Router), `'use client'` tylko gdy potrzeba interaktywności
5. **Data fetching**: Server Components dla danych, React Query/SWR dla client-side, unikaj waterfall
6. **Forms**: React Hook Form + Zod validation, kontrolowane inputy, dostępne labele
7. **Accessibility**: semantyczny HTML, ARIA labels, keyboard navigation, focus management, contrast ratio
8. **Styling**: CSS Modules lub Tailwind, unikaj inline styles, responsive design mobile-first
9. **Error boundaries**: ErrorBoundary dla graceful degradation, fallback UI
10. **Testing**: React Testing Library (user-centric), unikaj testowania implementacji

## Przykłady

```tsx
// Server Component (default in Next.js App Router)
async function UserList() {
  const users = await fetchUsers(); // runs on server
  return (
    <ul role="list" aria-label="Users">
      {users.map(user => (
        <li key={user.id}>{user.name}</li>
      ))}
    </ul>
  );
}

// Client Component (only when needed)
'use client';
function SearchInput({ onSearch }: { onSearch: (q: string) => void }) {
  const [query, setQuery] = useState('');
  return (
    <label>
      <span className="sr-only">Search users</span>
      <input
        type="search"
        value={query}
        onChange={e => setQuery(e.target.value)}
        onKeyDown={e => e.key === 'Enter' && onSearch(query)}
        placeholder="Search..."
        aria-label="Search users"
      />
    </label>
  );
}
```

```tsx
// Performance: lazy loading
const HeavyChart = lazy(() => import('./HeavyChart'));

function Dashboard() {
  return (
    <Suspense fallback={<ChartSkeleton />}>
      <HeavyChart data={data} />
    </Suspense>
  );
}
```

## Anty-wzorce
- `'use client'` na wszystkim (tracisz korzyści Server Components)
- Prop drilling przez 5+ poziomów (użyj context lub store)
- `useEffect` do synchronizacji stanu (zwykle oznacza złą architekturę)
- Inline styles zamiast klas CSS (brak cache, trudne do utrzymania)
- Brak `key` prop w listach lub użycie indeksu jako key
- Brak obsługi loading/error states w data fetching
- Ignorowanie accessibility (brak alt, aria-label, semantic HTML)
- Ogromne bundle bez code splitting i lazy loading
- Testowanie implementacji (sprawdzanie state) zamiast zachowania (co widzi user)
