---
name: "E2E Testing"
version: "1.0.0"
description: "Playwright/Cypress setup, Page Object Model, stable selectors, retry logic, CI integration"
tags:
  - e2e
  - testing
  - playwright
  - cypress
  - automation
---

# E2E Testing

## Kiedy używać
Przy tworzeniu testów end-to-end. Aktywuj ten skill gdy:
- Konfigurujesz framework E2E (Playwright/Cypress)
- Piszesz testy dla krytycznych ścieżek użytkownika
- Implementujesz Page Object Model
- Stabilizujesz flaky tests
- Integrujesz E2E z CI/CD pipeline

## Instrukcje
1. **Framework**: Playwright (preferowany — multi-browser, auto-wait) lub Cypress
2. **Page Object Model**: enkapsuluj selektory i akcje w klasach Page, testy używają metod biznesowych
3. **Selectors**: `data-testid` (stabilne) > role/label (accessibility) > CSS class (fragile) > XPath (avoid)
4. **Auto-wait**: Playwright czeka automatycznie — nie dodawaj `sleep()` / `wait()`
5. **Test isolation**: każdy test niezależny, własne dane testowe, cleanup po teście
6. **Critical paths**: testuj najważniejsze flow (login, checkout, registration), nie każdy button
7. **Retry logic**: `retries: 2` w config, nie w testach — flaky test = bug w teście lub aplikacji
8. **Visual regression**: screenshot comparison dla UI-heavy aplikacji
9. **CI integration**: headless mode, artifacts (screenshots, videos on failure), parallel execution
10. **Accessibility**: `axe-core` integration, sprawdzaj a11y w E2E testach

## Przykłady

```typescript
// Page Object Model
class LoginPage {
  constructor(private page: Page) {}

  async goto() {
    await this.page.goto('/login');
  }

  async login(email: string, password: string) {
    await this.page.getByLabel('Email').fill(email);
    await this.page.getByLabel('Password').fill(password);
    await this.page.getByRole('button', { name: 'Sign in' }).click();
  }

  async expectError(message: string) {
    await expect(this.page.getByRole('alert')).toContainText(message);
  }
}

// Test using Page Object
test('successful login redirects to dashboard', async ({ page }) => {
  const loginPage = new LoginPage(page);
  await loginPage.goto();
  await loginPage.login('user@example.com', 'password123');
  await expect(page).toHaveURL('/dashboard');
});

test('invalid credentials show error', async ({ page }) => {
  const loginPage = new LoginPage(page);
  await loginPage.goto();
  await loginPage.login('user@example.com', 'wrong');
  await loginPage.expectError('Invalid email or password');
});
```

```typescript
// playwright.config.ts
export default defineConfig({
  testDir: './e2e',
  retries: process.env.CI ? 2 : 0,
  use: {
    baseURL: 'http://localhost:3000',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
    trace: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { ...devices['Desktop Chrome'] } },
    { name: 'firefox', use: { ...devices['Desktop Firefox'] } },
  ],
});
```

## Anty-wzorce
- `sleep(5000)` zamiast auto-wait / explicit wait
- Selektory CSS oparte na klasach stylów (`.btn-primary`) — zmieniają się przy redesignie
- Testy zależne od siebie (test B wymaga danych z testu A)
- Testowanie każdego elementu UI zamiast krytycznych ścieżek
- Brak cleanup danych testowych (testy psują się nawzajem)
- Uruchamianie E2E na każdym PR (wolne) — uruchamiaj na merge do main
- Brak screenshots/video on failure (trudne debugowanie w CI)
- Hardcoded test data zamiast factory/fixtures
