---
inclusion: fileMatch
fileMatchPattern: 'packages/*/package.json'
description: 'Monorepo package.json hygiene — prevents the prod-boot chain bug class documented in g-boss-mvp 2026-05-11'
---

# Monorepo Package Hygiene

When a package.json in a pnpm/turbo workspace points its `main` / `types`
/ `exports` at raw TypeScript source, it creates a silent, latent
production bug that only surfaces at `node dist/main.js` time — never
during jest, vitest, ts-node, or `nest start --watch`.

The g-boss-mvp MVP hit this twice: once in `@g-boss/shared-types`
(commit `40bdeae`) and again in `@g-boss/shared-utils` (commit
`7a58ec6`). Each one took a multi-commit debugging chain to diagnose
because every test path transparently resolved `.ts` while `node
dist/main.js` expected compiled `.js`.

## The anti-pattern (never do this)

```json
{
  "name": "@org/shared-utils",
  "type": "module",
  "main": "./src/index.ts",
  "types": "./src/index.ts",
  "exports": {
    ".": { "types": "./src/index.ts", "default": "./src/index.ts" }
  },
  "scripts": { "build": "tsc --noEmit" }
}
```

Why it's dangerous:

1. `--noEmit` — the build script produces nothing, but `turbo run build`
   still marks it green.
2. `main: ./src/*.ts` — consumers that run compiled code (`node
   dist/main.js`, Docker image runtime, Vercel / Railway prod boot)
   fail with `SyntaxError: Unexpected token 'export'` or `ERR_REQUIRE_ESM`.
3. `type: module` adds ambiguity — ESM vs CJS interop traps.
4. Jest/vitest/ts-node hide the bug because each transparently handles
   `.ts` imports.

## The correct pattern

```json
{
  "name": "@org/shared-utils",
  "main": "./dist/index.js",
  "types": "./dist/index.d.ts",
  "exports": {
    ".": {
      "types": "./dist/index.d.ts",
      "default": "./dist/index.js"
    }
  },
  "files": ["dist"],
  "scripts": {
    "build": "tsc -p tsconfig.json",
    "type-check": "tsc -p tsconfig.json --noEmit"
  }
}
```

With a paired `tsconfig.json`:

```json
{
  "extends": "../../tsconfig.base.json",
  "compilerOptions": {
    "module": "commonjs",
    "moduleResolution": "node",
    "outDir": "./dist",
    "rootDir": "./src",
    "declaration": true,
    "declarationMap": true,
    "sourceMap": true
  },
  "include": ["src/**/*.ts"],
  "exclude": ["node_modules", "dist", "**/*.test.ts"]
}
```

## Checklist when creating or reviewing a workspace package

- [ ] `main` points at `./dist/*.js`, not `./src/*.ts`
- [ ] `types` points at `./dist/*.d.ts`, not `./src/*.ts`
- [ ] `exports.<path>.default` points at `./dist/*.js`
- [ ] `build` script runs `tsc` (NOT `tsc --noEmit`)
- [ ] Separate `type-check` script runs `tsc --noEmit`
- [ ] `files: ["dist"]` so npm publish (or workspace hoisting) includes
      only the compiled output
- [ ] `type: "module"` removed unless the package is genuinely ESM-only
      and every consumer uses ESM loaders
- [ ] `tsconfig.json` has explicit `module: commonjs` +
      `moduleResolution: node` for Node.js runtime targets
- [ ] After `pnpm -r build`, every workspace package has a populated
      `dist/` directory

## Verification loop

```bash
# From monorepo root
pnpm -r run build

# Each workspace package must have a dist/
for pkg in packages/*; do
  test -f "$pkg/dist/index.js" \
    && echo "OK: $pkg" \
    || echo "MISSING DIST: $pkg"
done

# The consumer app (e.g. NestJS API) must boot from compiled output
pnpm --filter '@org/api' run build
node apps/api/dist/main.js
# Expect: process boots without SyntaxError / ERR_REQUIRE_ESM /
# MODULE_NOT_FOUND on a workspace import.
```

## When the rule does NOT apply

- **Pure artifact packages** (no TS source, just a yaml / json file at
  the root) — e.g. `@org/openapi-contract`. No `main` / `types` /
  `exports` needed; consumers reach the artifact by file path in
  scripts. See `@g-boss/ai-contract` as the reference.

- **Type-only packages** (no runtime output) — declare
  `"exports": { ".": { "types": "./src/index.ts" } }` only. Consumers
  import types with `import type { ... }` only. Rare in practice; the
  NestJS DI `reflect-metadata` trap (see `senior-dev.md` Skill 5 on
  `import type` erasure) makes this a poor fit for backend monorepos.

- **Frontend-only packages consumed only by bundlers** — webpack /
  Vite / Turbopack resolve `.ts` imports natively via `resolve.extensionAlias`
  in project config. Even then, the moment one consumer runs through
  Node without a bundler, the rule applies.

## Related steering

- `senior-dev.md` — Skill 3 (DoD: "node dist/main.js boots" is part of
  the deploy DoD), Skill 4 (surgical scope when touching shared packages)
- `coding-standards.md` — import discipline (value vs type imports
  interact with NestJS DI metadata)
- `docker-patterns.md` (auto-loaded when editing Dockerfile) — multi-
  stage build expects `dist/` to exist in builder stage output

## Cross-reference: 2026-05-11 prod-boot chain incident

Full postmortem-style entry in `.kiro/knowledge/suggestions.md` under
"PROD-BOOT CHAIN CLOSED 🎉". 5-commit debug chain:

1. `40bdeae` — shared-types dist emit (fixed the first instance)
2. `3d9ab7f` — forwardRef DI cycle (separate bug, surfaced after #1)
3. `10b7a26` — systemic `import type` codemod (different layer)
4. `539875a` — envFilePath for node dist/main.js
5. `7a58ec6` — shared-utils dist emit (identical to #1, missed because
   symptom looked different until #1 fix exposed it)

**Takeaway:** applying this rule proactively on every new workspace
package would have prevented #1 and #5 entirely, shortening the debug
chain from 5 commits to 3.
