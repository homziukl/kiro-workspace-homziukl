---
name: "Visual Regression Testing"
version: "1.0.0"
description: "Percy, Chromatic, BackstopJS, screenshot comparison, visual diff"
tags:
  - visual-regression
  - percy
  - chromatic
  - backstopjs
  - screenshot-testing
  - ui-testing
---

# Visual Regression Testing

## Kiedy używać
Aktywuj ten skill gdy:
- Wykrywanie niezamierzonych zmian wizualnych w UI po zmianach kodu
- Konfiguracja Percy, Chromatic lub BackstopJS w projekcie
- Integracja visual regression z CI/CD pipeline
- Testowanie responsywności na wielu viewport'ach
- Porównywanie screenshot'ów baseline vs current
- Zarządzanie visual review workflow (approve/reject)
- Komenda `#qa-plan` aktywuje ten skill w kontekście strategii testowania

## Instrukcje

### Core Concept
Visual regression testing captures screenshots of UI components or pages,
then compares them against approved baselines to detect unintended changes.

```
Code Change → Capture Screenshots → Compare vs Baseline → Diff Report → Approve/Reject
```

### Percy (cloud-based, Playwright/Cypress integration)
```bash
npm install --save-dev @percy/cli @percy/playwright
```

```typescript
// Playwright + Percy
import { test } from '@playwright/test';
import percySnapshot from '@percy/playwright';

test('homepage visual test', async ({ page }) => {
  await page.goto('/');
  await page.waitForLoadState('networkidle');
  await percySnapshot(page, 'Homepage');
});

test('product card responsive', async ({ page }) => {
  // Test multiple viewports
  for (const width of [375, 768, 1280]) {
    await page.setViewportSize({ width, height: 800 });
    await page.goto('/products');
    await percySnapshot(page, `Product List - ${width}px`);
  }
});
```

```bash
# Run with Percy token
PERCY_TOKEN=xxx npx percy exec -- npx playwright test
```

### Chromatic (Storybook-native)
```bash
npm install --save-dev chromatic
```

```json
// package.json
{
  "scripts": {
    "chromatic": "chromatic --project-token=xxx --exit-zero-on-changes"
  }
}
```

Chromatic captures every Storybook story automatically — no extra test code needed.
Each story becomes a visual test. Changes are reviewed in Chromatic's web UI.

```typescript
// Component story — automatically becomes a visual test
export const Primary: Story = {
  args: { variant: 'primary', label: 'Click me' },
};
export const Disabled: Story = {
  args: { variant: 'primary', label: 'Click me', disabled: true },
};
// Chromatic captures both states and diffs against baseline
```

### BackstopJS (self-hosted, open source)
```bash
npm install -g backstopjs
backstop init  # creates backstop.json
```

```json
// backstop.json
{
  "id": "my-project",
  "viewports": [
    { "label": "phone", "width": 375, "height": 812 },
    { "label": "tablet", "width": 768, "height": 1024 },
    { "label": "desktop", "width": 1280, "height": 800 }
  ],
  "scenarios": [
    {
      "label": "Homepage",
      "url": "http://localhost:3000",
      "selectors": ["document"],
      "delay": 1000,
      "misMatchThreshold": 0.1
    },
    {
      "label": "Login Form",
      "url": "http://localhost:3000/login",
      "selectors": [".login-form"],
      "hoverSelector": ".submit-btn",
      "delay": 500
    }
  ],
  "engine": "playwright"
}
```

```bash
backstop reference  # capture baseline screenshots
backstop test       # compare current vs baseline
backstop approve    # approve current as new baseline
backstop openReport # view HTML diff report
```

### Handling Dynamic Content
Dynamic content (dates, avatars, ads) causes false positives:
```json
// BackstopJS: hide dynamic elements
{
  "hideSelectors": [".timestamp", ".ad-banner", ".avatar"],
  "removeSelectors": [".cookie-popup"]
}
```

```typescript
// Percy: freeze animations and hide dynamic content
await page.evaluate(() => {
  document.querySelectorAll('.animated').forEach(el => {
    (el as HTMLElement).style.animation = 'none';
  });
});
await percySnapshot(page, 'Static Page', {
  percyCSS: '.dynamic-content { visibility: hidden; }',
});
```

### CI/CD Integration
```yaml
# GitHub Actions
- name: Visual regression tests
  run: |
    npm run build-storybook
    npx chromatic --project-token=${{ secrets.CHROMATIC_TOKEN }}
  env:
    CHROMATIC_TOKEN: ${{ secrets.CHROMATIC_TOKEN }}
```

### Threshold Configuration
- **Pixel diff threshold**: 0.1% — catches subtle changes (font rendering, anti-aliasing)
- **Structural threshold**: ignore anti-aliasing differences across OS/browsers
- **Per-scenario threshold**: higher for dynamic pages, lower for static components

## Przykłady

### Example: Design system component library
Each component has Storybook stories → Chromatic captures all variants (sizes, states, themes) → PR review includes visual diff → designer approves/rejects in Chromatic UI.

### Example: Multi-browser visual testing
```typescript
// Playwright projects for cross-browser visual testing
const config: PlaywrightTestConfig = {
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'firefox', use: { browserName: 'firefox' } },
    { name: 'webkit', use: { browserName: 'webkit' } },
  ],
};
// Percy captures separate baselines per browser
```

### Example: Dark mode visual regression
```typescript
test('dark mode toggle', async ({ page }) => {
  await page.goto('/settings');
  await percySnapshot(page, 'Settings - Light Mode');
  await page.click('[data-testid="dark-mode-toggle"]');
  await percySnapshot(page, 'Settings - Dark Mode');
});
```

## Anty-wzorce

1. **No baseline management**: baselines must be versioned and approved — random screenshots are useless
2. **Testing entire pages instead of components**: page-level tests are flaky — prefer component-level snapshots
3. **Ignoring dynamic content**: dates, ads, avatars cause false positives — hide or mock them
4. **Zero threshold**: pixel-perfect matching across OS/browsers is impossible — use 0.1-0.5% threshold
5. **No CI integration**: visual tests only run locally lose value — automate in pipeline
6. **Too many scenarios**: 500 screenshots per PR is unmanageable — focus on critical user flows
7. **Approving without reviewing**: auto-approving all changes defeats the purpose — review diffs carefully
8. **No responsive testing**: testing only desktop misses mobile layout breaks — test key viewports
