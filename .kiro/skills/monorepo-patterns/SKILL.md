---
name: "Monorepo Patterns"
version: "1.0.0"
description: "Nx, Turborepo, Lerna, pnpm workspaces, shared packages, build caching, affected detection, changesets"
tags:
  - monorepo
  - nx
  - turborepo
  - lerna
  - pnpm-workspaces
  - build-caching
  - changesets
---

# Monorepo Patterns

## Kiedy używać
Aktywuj ten skill gdy:
- Setting up a monorepo (Nx, Turborepo, Lerna, pnpm workspaces)
- Sharing code between packages (shared libraries, types, configs)
- Implementing build caching (local and remote)
- Running only affected tests/builds on changes
- Managing versioning and changelogs (changesets)
- Optimizing CI/CD for monorepo (parallel builds, caching)

## Instrukcje

### Tool Selection
```
Nx:
  Best for: large teams, enterprise, integrated dev experience
  Features: project graph, generators, plugins, remote caching
  Languages: JS/TS, Go, Java, .NET (via plugins)
  Setup: npx create-nx-workspace@latest

Turborepo:
  Best for: JS/TS projects, simple setup, Vercel ecosystem
  Features: task pipeline, remote caching, pruned deploys
  Setup: npx create-turbo@latest

pnpm workspaces:
  Best for: lightweight, no extra tooling, fast installs
  Features: workspace protocol, strict dependency isolation
  Setup: pnpm-workspace.yaml + workspace:* protocol

Lerna (legacy, now maintained by Nx):
  Best for: existing Lerna projects, npm publishing
  Features: versioning, publishing, changelog generation
```

### Monorepo Structure
```
my-monorepo/
├── apps/
│   ├── web/              # Next.js frontend
│   ├── api/              # Express backend
│   └── mobile/           # React Native app
├── packages/
│   ├── ui/               # shared UI components
│   ├── config/           # shared ESLint, TS, Prettier configs
│   ├── types/            # shared TypeScript types
│   └── utils/            # shared utility functions
├── turbo.json            # Turborepo pipeline config
├── pnpm-workspace.yaml   # workspace definition
├── package.json          # root scripts
└── .changeset/           # changeset config
```

### Build Caching
```json
// turbo.json
{
  "pipeline": {
    "build": {
      "dependsOn": ["^build"],     // build deps first
      "outputs": ["dist/**", ".next/**"],
      "cache": true
    },
    "test": {
      "dependsOn": ["build"],
      "cache": true
    },
    "lint": {
      "cache": true
    },
    "dev": {
      "cache": false,              // never cache dev server
      "persistent": true
    }
  }
}

// Remote caching (Turborepo):
// npx turbo login && npx turbo link
// Nx: nx connect (Nx Cloud)
```

### Affected Detection
```bash
# Turborepo: run only affected tasks
turbo run test --filter=...[origin/main]

# Nx: run affected
nx affected --target=test --base=origin/main

# pnpm: filter by changed packages
pnpm --filter "...[origin/main]" test

# CI optimization: only build/test what changed
# Saves 50-90% CI time on large monorepos
```

### Changesets (Versioning)
```bash
# Setup
npx changeset init

# Add changeset (developer runs before PR)
npx changeset
# → select packages, bump type (major/minor/patch), description

# CI: version and publish
npx changeset version    # updates package.json + CHANGELOG.md
npx changeset publish    # publishes to npm
```

### Shared Package Pattern
```json
// packages/ui/package.json
{
  "name": "@myorg/ui",
  "main": "./dist/index.js",
  "types": "./dist/index.d.ts",
  "scripts": { "build": "tsup src/index.ts --dts" }
}

// apps/web/package.json
{
  "dependencies": {
    "@myorg/ui": "workspace:*"    // pnpm workspace protocol
  }
}
```

## Przykłady

### Example: pnpm-workspace.yaml
```yaml
packages:
  - 'apps/*'
  - 'packages/*'
```

### Example: Nx project graph
```bash
# Visualize dependency graph
nx graph
# Shows which packages depend on which — helps understand impact of changes
```

## Anty-wzorce

1. **No build caching**: monorepo CI without caching is slower than polyrepo — enable local + remote caching
2. **Circular dependencies**: package A depends on B depends on A — restructure or extract shared code
3. **No affected detection**: running all tests on every PR wastes CI time — use affected/filter
4. **Shared node_modules without workspaces**: phantom dependencies — use pnpm strict mode
5. **No code ownership**: unclear who owns which package — use CODEOWNERS file per package
6. **Monorepo without tooling**: raw npm workspaces at scale is painful — use Nx or Turborepo
7. **Publishing without changesets**: manual version bumps are error-prone — automate with changesets
