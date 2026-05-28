---
inclusion: manual
description: "Testy E2E: Page Object Model, stabilne selektory, retry logic"
---

# E2E Test — workflow tworzenia testów end-to-end

## Proces

### 1. Identyfikacja krytycznych ścieżek
- Zidentyfikuj najważniejsze user journeys (login, zakup, rejestracja)
- Priorytetyzuj: revenue-critical > frequently used > edge cases
- Ogranicz liczbę E2E testów — są wolne i kruche

### 2. Page Object Model
- Wydziel selektory i akcje do osobnych klas/obiektów
- Jeden Page Object per strona/komponent
- Reusable metody: `login()`, `fillForm()`, `submitOrder()`

### 3. Stabilne selektory
- Priorytet: `data-testid` > `role` > CSS class > tekst
- NIGDY nie używaj dynamicznych klas CSS (np. `.css-1a2b3c`)
- Dodaj `data-testid` do kluczowych elementów UI

### 4. Retry logic i czekanie
- Używaj `waitFor` / `expect().toBeVisible()` zamiast `sleep()`
- Dodaj retry dla niestabilnych operacji (network, animations)
- Timeout: 30s dla page load, 10s dla elementów, 5s dla akcji

### 5. Uruchomienie
- Headless mode dla CI, headed dla debugowania
- Równoległe uruchamianie testów (sharding)
- Screenshot/video przy failure dla łatwiejszego debugowania

## Playwright template

```typescript
import { test, expect } from '@playwright/test';

test('user can login and see dashboard', async ({ page }) => {
  await page.goto('/login');
  await page.fill('[data-testid="email"]', 'user@example.com');
  await page.fill('[data-testid="password"]', 'password123');
  await page.click('[data-testid="submit"]');
  await expect(page.locator('[data-testid="dashboard"]')).toBeVisible();
});
```

## CI Integration
- Uruchamiaj E2E testy po deployment na staging
- Osobny job w pipeline (nie blokuj unit testów)
- Retry failed tests 1-2 razy (flaky test mitigation)
