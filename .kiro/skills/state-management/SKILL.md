---
name: "State Management"
version: "1.0.0"
description: "Redux Toolkit, Zustand, Jotai, Pinia, Svelte stores, signals, TanStack Query, SWR, XState"
tags:
  - state-management
  - redux
  - zustand
  - jotai
  - pinia
  - tanstack-query
  - xstate
---

# State Management

## Kiedy używać
Aktywuj ten skill gdy:
- Wybór strategii state management dla projektu
- Praca z plikami w `**/store/**`, `**/stores/**`, `**/state/**`
- Implementacja global state (Redux Toolkit, Zustand, Jotai, Pinia)
- Zarządzanie server state (TanStack Query, SWR)
- Modelowanie complex state machines (XState)
- Decyzja: local vs global vs server vs URL state
- Migracja między bibliotekami state management

## Instrukcje

### State Categories — Where Does It Belong?

| Category | Description | Solution |
|----------|-------------|----------|
| Local state | Component-specific (form input, toggle) | useState, useReducer |
| Shared state | Used by sibling/cousin components | Lift up, context, or store |
| Global state | App-wide (auth, theme, locale) | Zustand, Redux, Jotai, Pinia |
| Server state | Data from API (cached, stale, loading) | TanStack Query, SWR |
| URL state | Filters, pagination, search params | URL search params, router |
| Form state | Complex form with validation | React Hook Form, Formik |

**Rule of thumb**: keep state as close to where it's used as possible. Lift up only when needed.

### Zustand (React — recommended for most cases)
```typescript
import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';

interface AuthStore {
  user: User | null;
  isAuthenticated: boolean;
  login: (credentials: Credentials) => Promise<void>;
  logout: () => void;
}

const useAuthStore = create<AuthStore>()(
  devtools(
    persist(
      (set) => ({
        user: null,
        isAuthenticated: false,
        login: async (credentials) => {
          const user = await api.login(credentials);
          set({ user, isAuthenticated: true });
        },
        logout: () => set({ user: null, isAuthenticated: false }),
      }),
      { name: 'auth-storage' }
    )
  )
);

// Usage in component
const user = useAuthStore((state) => state.user);  // selective subscription
```

Why Zustand: minimal boilerplate, no providers, selective subscriptions, middleware support.

### Redux Toolkit (React — complex apps with strict patterns)
```typescript
import { createSlice, configureStore } from '@reduxjs/toolkit';
import { createApi, fetchBaseQuery } from '@reduxjs/toolkit/query/react';

const cartSlice = createSlice({
  name: 'cart',
  initialState: { items: [], total: 0 },
  reducers: {
    addItem: (state, action) => { state.items.push(action.payload); },
    removeItem: (state, action) => {
      state.items = state.items.filter(i => i.id !== action.payload);
    },
  },
});

// RTK Query for server state
const api = createApi({
  baseQuery: fetchBaseQuery({ baseUrl: '/api' }),
  endpoints: (builder) => ({
    getProducts: builder.query({ query: () => '/products' }),
  }),
});
```

When Redux: large teams needing strict patterns, complex state logic, time-travel debugging.

### Jotai (React — atomic state)
```typescript
import { atom, useAtom } from 'jotai';

const countAtom = atom(0);
const doubleAtom = atom((get) => get(countAtom) * 2);  // derived atom
const asyncAtom = atom(async () => {
  const response = await fetch('/api/data');
  return response.json();
});

// Usage
const [count, setCount] = useAtom(countAtom);
const [double] = useAtom(doubleAtom);  // auto-updates when countAtom changes
```

When Jotai: fine-grained reactivity, many independent atoms, bottom-up state composition.

### Pinia (Vue)
```typescript
import { defineStore } from 'pinia';

export const useCartStore = defineStore('cart', {
  state: () => ({ items: [], coupon: null }),
  getters: {
    total: (state) => state.items.reduce((sum, i) => sum + i.price, 0),
    itemCount: (state) => state.items.length,
  },
  actions: {
    async addItem(product) {
      const item = await api.addToCart(product.id);
      this.items.push(item);
    },
  },
});
```

### TanStack Query (Server State)
```typescript
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';

// Fetch with caching, refetching, stale management
const { data, isLoading, error } = useQuery({
  queryKey: ['products', { page, category }],
  queryFn: () => api.getProducts({ page, category }),
  staleTime: 5 * 60 * 1000,  // 5 minutes before refetch
});

// Mutation with optimistic update
const queryClient = useQueryClient();
const mutation = useMutation({
  mutationFn: api.updateProduct,
  onMutate: async (newProduct) => {
    await queryClient.cancelQueries({ queryKey: ['products'] });
    const previous = queryClient.getQueryData(['products']);
    queryClient.setQueryData(['products'], (old) => /* optimistic update */);
    return { previous };
  },
  onError: (err, vars, context) => {
    queryClient.setQueryData(['products'], context.previous);
  },
  onSettled: () => queryClient.invalidateQueries({ queryKey: ['products'] }),
});
```

### XState (State Machines)
```typescript
import { createMachine, assign } from 'xstate';

const checkoutMachine = createMachine({
  id: 'checkout',
  initial: 'cart',
  context: { items: [], error: null },
  states: {
    cart: { on: { PROCEED: 'shipping' } },
    shipping: { on: { SUBMIT: 'payment', BACK: 'cart' } },
    payment: {
      on: { PAY: 'processing' },
      states: { /* nested states */ },
    },
    processing: {
      invoke: {
        src: 'processPayment',
        onDone: 'success',
        onError: { target: 'payment', actions: assign({ error: (_, e) => e.data }) },
      },
    },
    success: { type: 'final' },
  },
});
```

When XState: complex flows (checkout, onboarding), many states with strict transitions, visual state charts.

### Svelte Stores
```typescript
import { writable, derived, readable } from 'svelte/store';

const count = writable(0);
const doubled = derived(count, ($count) => $count * 2);

// Auto-subscription in Svelte components with $
// <p>{$count} × 2 = {$doubled}</p>
```

## Przykłady

### Example: Choosing the right tool
- Simple app, few shared states → Zustand or Jotai
- Large team, strict patterns needed → Redux Toolkit
- Vue project → Pinia (official, first-class support)
- API-heavy app → TanStack Query for server state + Zustand for UI state
- Complex multi-step flow → XState for the flow + Zustand for global state
- Svelte project → built-in stores

### Example: Combining server + client state
```typescript
// Server state: TanStack Query
const { data: products } = useQuery({ queryKey: ['products'], queryFn: fetchProducts });

// Client state: Zustand
const selectedIds = useCartStore((s) => s.selectedIds);

// Derived: combine both
const selectedProducts = products?.filter(p => selectedIds.includes(p.id));
```

## Anty-wzorce

1. **Everything in global state**: form inputs, UI toggles don't belong in Redux/Zustand
2. **Duplicating server state**: if TanStack Query caches it, don't copy to Redux
3. **Prop drilling avoidance via global state**: use composition or context first
4. **No selectors**: subscribing to entire store causes unnecessary re-renders
5. **Mutable state updates outside Immer**: Redux Toolkit uses Immer, but raw reducers must be immutable
6. **State machine without XState**: complex if/else chains for multi-step flows — use a state machine
7. **Over-engineering**: 3-component app doesn't need Redux — useState is fine
8. **No devtools**: always enable devtools middleware in development for debugging
