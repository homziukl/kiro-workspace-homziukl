---
name: "Svelte Patterns"
version: "1.0.0"
description: "SvelteKit, reactivity, stores, server-side rendering, and form actions"
tags:
  - svelte
  - sveltekit
  - reactivity
  - ssr
  - frontend
---

# Svelte Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Piszesz lub przeglądasz kod Svelte (`.svelte` files)
- Budujesz aplikację z SvelteKit
- Implementujesz reactivity i stores
- Konfigurujesz SSR, SSG, lub SPA mode
- Tworzysz form actions i load functions
- Optymalizujesz performance Svelte app

## Instrukcje

### Svelte 5 Reactivity (Runes)
1. `$state` — reactive state declaration: `let count = $state(0);`
2. `$derived` — computed values: `let doubled = $derived(count * 2);`
3. `$effect` — side effects on state change: `$effect(() => { console.log(count); });`
4. `$props` — component props: `let { name, age = 25 } = $props();`
5. `$bindable` — two-way bindable props: `let { value = $bindable() } = $props();`
6. Fine-grained reactivity: Svelte 5 tracks individual properties, not whole objects
7. `$state.raw` — non-deeply-reactive state for large objects/arrays (performance)

### Svelte 4 Reactivity (Legacy)
1. `let count = 0;` — top-level variables are reactive
2. `$:` reactive declarations: `$: doubled = count * 2;`
3. `$:` reactive statements: `$: console.log('count changed:', count);`
4. Assignment triggers reactivity: `array = [...array, newItem]` (nie `array.push()`)
5. `{#each items as item (item.id)}` — keyed each blocks dla efficient updates

### Stores
1. `writable(initialValue)` — read/write store, `readable(value, start)` — read-only
2. `derived(store, $store => transform($store))` — computed from other stores
3. `$store` syntax — auto-subscribe w components (unsubscribe on destroy)
4. Custom stores: object z `subscribe` method (+ optional `set`, `update`)
5. Context API: `setContext(key, value)`, `getContext(key)` — component tree scoped
6. Store contract: anything with `.subscribe()` is a store — RxJS Observable compatible

### SvelteKit Routing
1. File-based routing: `src/routes/about/+page.svelte` → `/about`
2. Dynamic routes: `src/routes/users/[id]/+page.svelte` → `/users/123`
3. Layout: `+layout.svelte` — shared UI, `+layout.server.ts` — shared data loading
4. Groups: `(auth)/login`, `(auth)/register` — shared layout without URL segment
5. Rest params: `[...slug]` — catch-all routes
6. Optional params: `[[lang]]/about` — with or without param

### Load Functions
1. `+page.ts` — universal load (runs on server + client): `export function load({ params, fetch })`
2. `+page.server.ts` — server-only load: access DB, secrets, server-only APIs
3. `depends()` — declare dependencies for `invalidate()`
4. `parent()` — access parent layout's data
5. Error handling: `throw error(404, 'Not found')` — SvelteKit error page
6. Redirect: `throw redirect(303, '/login')` — server-side redirect

### Form Actions
1. `+page.server.ts`: `export const actions = { default: async ({ request }) => { ... } }`
2. Named actions: `actions = { create: async () => {}, delete: async () => {} }`
3. `<form method="POST" action="?/create">` — progressive enhancement
4. `use:enhance` — client-side form enhancement (no full page reload)
5. Validation: return `fail(400, { errors })` — form stays filled, shows errors
6. `$page.form` — access action return data in component

### SSR / SSG / SPA
1. `export const ssr = true;` (default) — server-side rendering
2. `export const prerender = true;` — static site generation at build time
3. `export const csr = false;` — disable client-side JS (pure HTML)
4. Adapter: `adapter-auto`, `adapter-node`, `adapter-static`, `adapter-vercel`
5. Streaming: SvelteKit streams HTML as data loads — fast TTFB

## Przykłady

### Svelte 5 component with runes
```svelte
<script>
  let { items = $bindable([]) } = $props();
  let filter = $state('');
  let filtered = $derived(
    items.filter(item => item.name.toLowerCase().includes(filter.toLowerCase()))
  );

  function addItem(name) {
    items = [...items, { id: crypto.randomUUID(), name }];
  }
</script>

<input bind:value={filter} placeholder="Filter..." />
<ul>
  {#each filtered as item (item.id)}
    <li>{item.name}</li>
  {/each}
</ul>
```

### SvelteKit form action
```typescript
// +page.server.ts
import { fail, redirect } from '@sveltejs/kit';

export const actions = {
  create: async ({ request, locals }) => {
    const data = await request.formData();
    const name = data.get('name')?.toString();
    if (!name || name.length < 2) {
      return fail(400, { name, error: 'Name must be at least 2 characters' });
    }
    const item = await locals.db.items.create({ name });
    throw redirect(303, `/items/${item.id}`);
  }
};
```

### Custom store
```typescript
import { writable } from 'svelte/store';

function createTodoStore() {
  const { subscribe, set, update } = writable<Todo[]>([]);
  return {
    subscribe,
    add: (text: string) => update(todos => [...todos, { id: crypto.randomUUID(), text, done: false }]),
    toggle: (id: string) => update(todos =>
      todos.map(t => t.id === id ? { ...t, done: !t.done } : t)
    ),
    remove: (id: string) => update(todos => todos.filter(t => t.id !== id)),
  };
}

export const todos = createTodoStore();
```

## Anty-wzorce

1. **Mutating arrays/objects**: `array.push(item)` nie triggeruje reactivity — fix: `array = [...array, item]`
2. **Over-using stores**: store dla local component state — fix: `$state` / `let` dla component-local state
3. **Blocking load functions**: sequential awaits w load — fix: `Promise.all()` dla parallel data fetching
4. **No error boundaries**: unhandled errors crash entire page — fix: `+error.svelte` pages, try/catch w load
5. **Client-side secrets**: importing API keys w `+page.ts` — fix: use `+page.server.ts` for sensitive data
6. **Ignoring progressive enhancement**: `use:enhance` bez fallback — fix: forms work without JS, enhance adds UX
7. **Huge components**: 300+ line `.svelte` files — fix: extract sub-components, use composition
8. **No keyed each blocks**: `{#each items as item}` without key — fix: `{#each items as item (item.id)}`
