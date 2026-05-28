---
name: "Docs as Code"
version: "1.0.0"
description: "Docusaurus, MkDocs, Sphinx, VitePress, automated API docs, versioned docs, search integration"
tags:
  - docusaurus
  - mkdocs
  - sphinx
  - vitepress
  - documentation
  - docs-as-code
  - versioned-docs
---

# Docs as Code

## Kiedy używać
Aktywuj ten skill gdy:
- Choosing a documentation framework (Docusaurus, MkDocs, VitePress, Sphinx)
- Setting up docs-as-code workflow (write → review → build → deploy)
- Implementing versioned documentation for multiple releases
- Integrating API reference docs with narrative documentation
- Setting up search (Algolia DocSearch, local search)
- Automating doc builds in CI/CD

## Instrukcje

### Framework Selection
```
Docusaurus (React-based):
  Best for: product docs, versioning, i18n, blog, MDX support
  Stack: React, MDX, Algolia search
  Deploy: Vercel, Netlify, GitHub Pages
  Setup: npx create-docusaurus@latest my-docs classic

MkDocs + Material:
  Best for: technical docs, Python projects, clean design
  Stack: Python, Markdown, mkdocstrings (API docs)
  Deploy: GitHub Pages (mkdocs gh-deploy)
  Setup: pip install mkdocs-material && mkdocs new my-docs

VitePress (Vue-based):
  Best for: Vue ecosystem, fast builds, lightweight
  Stack: Vue, Markdown, Vite
  Deploy: any static host
  Setup: npx vitepress init

Sphinx:
  Best for: Python API docs, academic, reStructuredText
  Stack: Python, RST/MyST, autodoc
  Deploy: Read the Docs
  Setup: sphinx-quickstart
```

### Docs-as-Code Workflow
```
1. Write: Markdown/MDX in docs/ directory alongside code
2. Review: PR review for docs changes (same as code)
3. Build: CI builds docs on every PR (catch broken links)
4. Test: link checker, spell checker, vale linter
5. Deploy: auto-deploy on merge to main
6. Version: tag docs with release versions
```

### Versioned Documentation
```javascript
// Docusaurus versioning
// Create version snapshot:
// npx docusaurus docs:version 2.0

// docusaurus.config.js
docs: {
  lastVersion: 'current',
  versions: {
    current: { label: '3.0 (next)', path: 'next' },
    '2.0': { label: '2.0', path: '2.0' },
    '1.0': { label: '1.0 (deprecated)', banner: 'unmaintained' },
  },
}
```

### Search Integration
```
Algolia DocSearch (free for OSS):
  1. Apply at docsearch.algolia.com
  2. Add config to docusaurus.config.js
  3. Algolia crawls and indexes automatically

Local search (no external service):
  Docusaurus: @easyops-cn/docusaurus-search-local
  MkDocs: built-in search plugin
  VitePress: built-in local search (minisearch)
```

### CI/CD for Docs
```yaml
# .github/workflows/docs.yml
name: Deploy Docs
on:
  push:
    branches: [main]
    paths: ['docs/**', 'docusaurus.config.js']
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - run: npm ci
      - run: npm run build        # build docs
      - run: npx linkinator ./build --recurse  # check links
      - uses: peaceiris/actions-gh-pages@v3
        with:
          publish_dir: ./build
```

## Przykłady

### Example: MkDocs Material setup
```yaml
# mkdocs.yml
site_name: My Project
theme:
  name: material
  palette:
    - scheme: default
      primary: indigo
  features:
    - navigation.tabs
    - navigation.sections
    - search.suggest
    - content.code.copy
plugins:
  - search
  - mkdocstrings:  # auto-generate API docs from docstrings
      handlers:
        python:
          paths: [src]
nav:
  - Home: index.md
  - Getting Started: getting-started.md
  - API Reference: api/
```

## Anty-wzorce

1. **Docs in separate repo**: keep docs next to code — they drift apart otherwise
2. **No CI for docs**: broken links and build errors go unnoticed — build docs in CI
3. **No versioning**: users on older versions need matching docs — version with releases
4. **Wiki instead of docs-as-code**: wikis lack review, versioning, and CI — use Markdown in repo
5. **No search**: docs without search are unusable at scale — add search from day one
6. **Stale screenshots**: screenshots go stale fast — use text descriptions or auto-generated screenshots
