---
name: "Playwright Automation"
version: "1.0.0"
description: "Browser automation: page navigation, form filling, screenshot, testing, scraping"
tags:
  - automation
  - browser
  - playwright
  - testing
---

# Playwright Automation

## Kiedy używać
- Automatyzacja interakcji z przeglądarką (formularze, kliknięcia, nawigacja)
- Web scraping z JavaScript-rendered content
- Screenshot i PDF generation z web pages
- E2E testing aplikacji webowych
- Monitoring dostępności stron

## Instrukcje
1. **Setup:**
   - Install: `npm init playwright@latest` lub `pip install playwright && playwright install`
   - Browsers: Chromium, Firefox, WebKit (wszystkie wbudowane)
   - Headless (default) lub headed (debug)
2. **Navigation & interaction:**
   - `page.goto(url)` — nawigacja
   - `page.click(selector)` — kliknięcie
   - `page.fill(selector, value)` — wypełnienie pola
   - `page.selectOption(selector, value)` — dropdown
   - `page.waitForSelector(selector)` — czekaj na element
   - `page.waitForNavigation()` — czekaj na nawigację
3. **Selectors (priorytet):**
   - `data-testid` — najstabilniejszy (`[data-testid="submit-btn"]`)
   - `role` — accessible (`role=button[name="Submit"]`)
   - `text` — czytelny (`text=Submit`)
   - `css` — fallback (`button.submit-btn`)
   - Unikaj: XPath, nth-child, complex CSS — kruche
4. **Screenshots & PDF:**
   - Full page: `page.screenshot({fullPage: true})`
   - Element: `element.screenshot()`
   - PDF: `page.pdf({format: 'A4'})` (Chromium only)
5. **Anti-detection (scraping):**
   - Realistic viewport i user-agent
   - Random delays między akcjami
   - Stealth plugin: `playwright-extra` + `stealth`
   - Respektuj robots.txt i rate limits
6. **Debugging:**
   - `PWDEBUG=1` — step-by-step debugger
   - `page.pause()` — breakpoint w kodzie
   - Trace viewer: `npx playwright show-trace trace.zip`

## Przykłady
```typescript
// Basic automation
import { chromium } from 'playwright';

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();

// Navigate and interact
await page.goto('https://example.com/login');
await page.fill('[data-testid="email"]', 'user@example.com');
await page.fill('[data-testid="password"]', 'password123');
await page.click('[data-testid="login-btn"]');

// Wait for navigation and verify
await page.waitForURL('**/dashboard');
const welcomeText = await page.textContent('h1');
console.log(`Logged in: ${welcomeText}`);

// Screenshot
await page.screenshot({ path: 'dashboard.png', fullPage: true });

await browser.close();
```

```python
# Python scraping example
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()

    page.goto('https://example.com/products')
    page.wait_for_selector('.product-card')

    # Extract data
    products = page.query_selector_all('.product-card')
    for product in products:
        name = product.query_selector('.name').inner_text()
        price = product.query_selector('.price').inner_text()
        print(f"{name}: {price}")

    browser.close()
```

```typescript
// E2E test with Playwright Test
import { test, expect } from '@playwright/test';

test('user can complete checkout', async ({ page }) => {
  await page.goto('/products');
  await page.click('[data-testid="add-to-cart"]');
  await page.click('[data-testid="checkout-btn"]');

  await page.fill('[data-testid="address"]', '123 Main St');
  await page.click('[data-testid="place-order"]');

  await expect(page.locator('[data-testid="order-confirmation"]'))
    .toBeVisible();
});
```

## Anty-wzorce
- Hardcoded waits (`page.waitForTimeout(5000)`) — użyj `waitForSelector`
- Selectors oparte na CSS classes — zmieniają się przy redesign
- Brak error handling — strona może nie załadować się
- Scraping bez rate limiting — zostaniesz zablokowany
- Ignorowanie cookie banners — blokują interakcję
- Brak cleanup (browser.close()) — memory leaks
