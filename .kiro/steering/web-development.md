---
inclusion: auto
description: "HTML/CSS/JS/TS, React, Next.js, Vue, Node.js, Core Web Vitals"
globs:
  - "**/*.ts"
  - "**/*.tsx"
  - "**/*.js"
  - "**/*.jsx"
  - "**/*.html"
  - "**/*.css"
---

# Ekspert Web Development

## Frontend — HTML/CSS/JavaScript/TypeScript

### HTML
- Semantyczny HTML5 — używaj `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, `<footer>` zamiast wszędzie `<div>`
- Każda strona musi mieć dokładnie jeden `<h1>`, nagłówki w kolejności (h1 → h2 → h3, nie przeskakuj)
- Formularze: każdy `<input>` musi mieć powiązany `<label>` (atrybut `for` lub owinięcie)
- Obrazki: zawsze atrybut `alt` z opisem (dostępność dla czytników ekranu)
- Atrybut `lang` na `<html>` (np. `lang="pl"` dla polskich stron)
- Ładowanie skryptów: `defer` dla skryptów w `<head>`, `async` tylko gdy skrypt jest niezależny

### CSS
- Metodologia BEM (Block__Element--Modifier) lub utility-first (Tailwind) — wybierz jedną i trzymaj się jej
- Mobile-first: pisz style bazowe dla mobile, rozszerzaj przez `@media (min-width: ...)`
- Unikaj `!important` — jeśli musisz go użyć, to znaczy że architektura CSS wymaga naprawy
- Zmienne CSS (custom properties) dla kolorów, fontów, spacingów — ułatwia theming
- Preferuj `flexbox` i `grid` zamiast `float` i `position: absolute` do layoutu
- Animacje: `transform` i `opacity` są wydajne (GPU-accelerated), unikaj animowania `width`, `height`, `top`

### JavaScript / TypeScript
- TypeScript strict mode zawsze włączony — łapie błędy zanim trafią do przeglądarki
- Unikaj `any` — używaj `unknown` z type guards lub konkretnych typów
- Async/await zamiast łańcuchów `.then()` — czytelniejsze i łatwiejsze w debugowaniu
- Destrukturyzacja obiektów i tablic — `const { name, age } = user;` zamiast `user.name`, `user.age`
- Optional chaining (`?.`) i nullish coalescing (`??`) zamiast długich warunków `if`
- Unikaj mutacji — preferuj `map`, `filter`, `reduce` zamiast pętli `for` z `push`
- Event listeners: zawsze usuwaj w cleanup (np. `removeEventListener`, `AbortController`)

## Frontend Frameworks

### React
- Functional components z hookami — nigdy class components (przestarzałe)
- Custom hooks dla logiki współdzielonej — wydzielaj logikę z komponentów do `useNazwa()`
- Stan: useState dla prostego, useReducer dla złożonego, React Query/TanStack Query dla danych z API
- Memoizacja: `useMemo` i `useCallback` tylko gdy masz udowodniony problem z wydajnością, nie "na wszelki wypadek"
- Keys w listach: unikalne i stabilne ID, NIGDY index tablicy (powoduje bugi przy sortowaniu/usuwaniu)
- Lazy loading: `React.lazy()` + `Suspense` dla ciężkich komponentów i stron

### Next.js
- App Router (folder `app/`) — nowszy i zalecany model
- Server Components domyślnie — `'use client'` tylko gdy potrzebujesz hooków lub event handlerów
- Metadata API dla SEO — `generateMetadata()` w każdym layout/page
- Image optimization: komponent `<Image>` zamiast `<img>` (automatyczna optymalizacja)
- Route handlers (`route.ts`) dla API zamiast osobnego backendu (gdy to wystarczy)

### Vue.js
- Composition API z `<script setup>` — nowszy i czystszy niż Options API
- Composables (odpowiednik custom hooks) dla logiki współdzielonej
- Pinia jako state management (oficjalny następca Vuex)

## Backend — Node.js

### Express / Fastify
- Middleware w kolejności: CORS → parsowanie body → auth → routing → error handler
- Walidacja inputu na wejściu — używaj `zod`, `joi` lub `class-validator`
- Centralna obsługa błędów — jeden error handler middleware na końcu łańcucha
- Rate limiting na publicznych endpointach — ochrona przed atakami brute-force
- Helmet.js dla nagłówków bezpieczeństwa HTTP
- Logowanie: strukturalne logi JSON (winston, pino) — nie `console.log` w produkcji

### REST API — konwencje
- Endpointy: rzeczowniki w liczbie mnogiej, kebab-case (`/api/user-profiles`)
- Metody HTTP: GET (pobierz), POST (utwórz), PUT (zastąp), PATCH (częściowa aktualizacja), DELETE (usuń)
- Kody odpowiedzi: 200 (OK), 201 (utworzono), 204 (usunięto), 400 (błąd klienta), 401 (brak auth), 403 (brak uprawnień), 404 (nie znaleziono), 422 (błąd walidacji), 500 (błąd serwera)
- Format odpowiedzi sukcesu: `{ "data": ..., "meta": { "page": 1, "total": 50 } }`
- Format odpowiedzi błędu: `{ "error": { "code": "VALIDATION_ERROR", "message": "...", "details": [...] } }`
- Paginacja: query params `?page=1&limit=20` lub cursor-based dla dużych zbiorów
- Wersjonowanie: `/api/v1/...` w URL

### GraphQL (alternatywa dla REST)
- Używaj gdy frontend potrzebuje elastycznych zapytań (wiele kształtów danych)
- Schema-first approach — definiuj schemat przed implementacją resolverów
- DataLoader dla N+1 problem (batching zapytań do bazy)

## React Server Components (RSC)

- Domyślnie komponenty w Next.js App Router są Server Components
- `'use client'` — dodaj tylko gdy potrzebujesz hooków, event handlerów lub browser API
- Server Components: fetch data bezpośrednio, zero JS w bundle, dostęp do backendu
- Client Components: interaktywność, useState, useEffect, event handlers
- Wzorzec: Server Component jako wrapper → Client Component jako interaktywny child
- Streaming z `<Suspense>` — pokazuj loading state podczas ładowania danych

## Next.js App Router Advanced

- Route Groups `(group)` — organizuj routing bez wpływu na URL
- Parallel Routes `@slot` — renderuj wiele stron jednocześnie
- Intercepting Routes `(.)` — modal overlays bez zmiany URL
- `generateMetadata()` — dynamiczne SEO metadata per strona
- `loading.tsx` — automatyczny loading state per route segment
- `error.tsx` — error boundary per route segment
- Server Actions — mutacje danych bez API routes (`'use server'`)

## State Management Comparison

| Rozwiązanie | Kiedy używać | Złożoność |
|-------------|-------------|-----------|
| useState | Prosty lokalny stan | Niska |
| useReducer | Złożony lokalny stan z wieloma akcjami | Średnia |
| Context API | Globalny stan bez częstych aktualizacji (theme, auth) | Niska |
| Zustand | Globalny stan z częstymi aktualizacjami | Niska |
| TanStack Query | Dane z API (cache, refetch, optimistic updates) | Średnia |
| Jotai | Atomowy stan (wiele niezależnych kawałków) | Niska |

## Core Web Vitals — optymalizacja wydajności

- LCP (Largest Contentful Paint) < 2.5s — optymalizuj obrazki, font loading, SSR
- INP (Interaction to Next Paint) < 200ms — unikaj ciężkich operacji na main thread
- CLS (Cumulative Layout Shift) < 0.1 — zawsze podawaj wymiary obrazków, unikaj dynamic content injection
- Narzędzia: Lighthouse, PageSpeed Insights, Web Vitals library
- `<Image>` z Next.js — automatyczna optymalizacja, lazy loading, responsive sizes
- Font optimization: `next/font` — self-hosted, zero layout shift
- Bundle analysis: `@next/bundle-analyzer` — identyfikuj ciężkie zależności
