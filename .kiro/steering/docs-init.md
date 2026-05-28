---
trigger: manual
command: "#docs-init"
description: "Documentation site scaffolding per framework — Docusaurus, MkDocs, VitePress step-by-step setup"
globs: []
---

# Documentation Site Scaffolding

## Activation
User types `#docs-init` to scaffold a documentation site.

## Step 1: Framework Selection
Ask the user:
- Which framework? (Docusaurus, MkDocs, VitePress)
- Project name?
- Is this for an existing project or standalone docs?
- Any specific requirements? (versioning, i18n, API docs, blog)

## Step 2: Docusaurus Setup
If Docusaurus selected:
```bash
npx create-docusaurus@latest docs classic --typescript
cd docs
npm run start
```

Post-scaffold:
1. Update `docusaurus.config.ts`: title, tagline, URL, org, project
2. Configure navbar and footer links
3. Add sidebar structure in `sidebars.ts`
4. Enable features:
   - Versioning: `npx docusaurus docs:version 1.0`
   - i18n: add `i18n` config with locales
   - Blog: already included in classic template
   - Search: add `@easyops-cn/docusaurus-search-local` or Algolia
   - Mermaid: add `@docusaurus/theme-mermaid`
5. Set up GitHub Actions for auto-deploy to GitHub Pages

## Step 3: MkDocs + Material Setup
If MkDocs selected:
```bash
pip install mkdocs-material mkdocstrings[python]
mkdocs new docs
cd docs
```

Post-scaffold:
1. Configure `mkdocs.yml`:
   ```yaml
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
     - mkdocstrings
   ```
2. Add navigation structure in `nav:` section
3. Enable features:
   - API docs: `mkdocstrings` plugin with Python handler
   - Versioning: `mike` plugin (`pip install mike`)
   - Blog: `mkdocs-blog-plugin`
   - Mermaid: `pymdownx.superfences` with custom fence
4. Deploy: `mkdocs gh-deploy` or CI pipeline

## Step 4: VitePress Setup
If VitePress selected:
```bash
npx vitepress init
```

Post-scaffold:
1. Configure `.vitepress/config.ts`:
   ```typescript
   export default defineConfig({
     title: 'My Project',
     description: 'Project documentation',
     themeConfig: {
       nav: [{ text: 'Guide', link: '/guide/' }],
       sidebar: { '/guide/': [{ text: 'Getting Started', link: '/guide/' }] },
       search: { provider: 'local' },
       socialLinks: [{ icon: 'github', link: 'https://github.com/...' }],
     },
   });
   ```
2. Add pages as Markdown files in project root or `docs/` directory
3. Enable features:
   - Search: built-in local search (MiniSearch)
   - Mermaid: `vitepress-plugin-mermaid`
   - i18n: locale routing configuration
4. Deploy: `vitepress build` → static output in `.vitepress/dist`

## Step 5: Common Post-Setup
Regardless of framework:
1. Add `.github/workflows/docs.yml` for CI/CD
2. Add link checker: `npx linkinator ./build --recurse`
3. Add spell checker: vale or cspell
4. Create initial pages:
   - `index.md` — landing page
   - `getting-started.md` — quick start guide
   - `api/` — API reference (if applicable)
   - `contributing.md` — contribution guide
5. Configure custom domain (if needed)

## Step 6: Verify
- Run dev server and check all pages render
- Verify search works
- Check responsive design (mobile)
- Validate all links
- Test build output
