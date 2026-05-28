---
inclusion: auto
description: "Zaawansowane typy TypeScript, strict mode, monorepo, build optimization"
globs:
  - "**/*.ts"
  - "**/*.tsx"
  - "**/tsconfig.json"
---

# TypeScript Advanced — zaawansowane wzorce

## Strict Mode
- Zawsze `"strict": true` w tsconfig.json
- `noUncheckedIndexedAccess` — wymusza sprawdzanie undefined przy dostępie do tablic/obiektów
- `exactOptionalPropertyTypes` — rozróżnia `undefined` od brakującej property

## Zaawansowane typy
- Generics: `function identity<T>(arg: T): T { return arg; }`
- Conditional types: `type IsString<T> = T extends string ? true : false`
- Mapped types: `type Readonly<T> = { readonly [K in keyof T]: T[K] }`
- Template literal types: `` type EventName = `on${Capitalize<string>}` ``
- Discriminated unions: `type Result = { ok: true; data: T } | { ok: false; error: Error }`
- `satisfies` operator — waliduj typ bez rozszerzania

## Unikaj `any`
- `unknown` zamiast `any` — wymusza type narrowing przed użyciem
- Type guards: `function isUser(x: unknown): x is User { ... }`
- `as const` dla literal types
- Zod / Valibot dla runtime validation z type inference

## Monorepo Patterns
- Turborepo / Nx dla zarządzania monorepo
- `tsconfig.json` z `references` dla project references
- Shared packages w `packages/` directory
- Path aliases: `@app/*`, `@shared/*`, `@ui/*`

## Build Optimization
- `tsc --incremental` — inkrementalna kompilacja
- `tsup` / `esbuild` — szybki bundling
- Tree shaking — eksportuj named exports, nie default
- Barrel exports (`index.ts`) ostrożnie — mogą blokować tree shaking
