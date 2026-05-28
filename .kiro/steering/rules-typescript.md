---
inclusion: auto
description: "TypeScript strict mode, no-any, ESM modules, Zod validation"
globs:
  - "**/*.ts"
  - "**/*.tsx"
  - "**/*.js"
  - "**/*.jsx"
---

# TypeScript Rules — reguły specyficzne dla TypeScript/JavaScript

## Strict Mode
- `"strict": true` w tsconfig.json — zawsze
- `"noUncheckedIndexedAccess": true` — bezpieczny dostęp do tablic
- `"noImplicitReturns": true` — wymusza return w każdej ścieżce

## No Any
- NIGDY `any` — używaj `unknown` z type guards
- `as` casting tylko gdy jesteś 100% pewien typu
- Zod/Valibot dla runtime validation z type inference
- `satisfies` operator do walidacji bez rozszerzania typu

## Exports
- Named exports > default exports (lepszy tree shaking, refactoring)
- Barrel exports (`index.ts`) ostrożnie — mogą blokować tree shaking
- Re-export types: `export type { User } from './types'`

## ESM Modules
- `"type": "module"` w package.json
- `import/export` zamiast `require/module.exports`
- `.js` extension w importach (dla ESM compatibility)

## Validation
- Zod dla schema validation: `const UserSchema = z.object({ name: z.string(), age: z.number() })`
- Infer types z Zod: `type User = z.infer<typeof UserSchema>`
- Waliduj na granicach: API input, form data, env variables
