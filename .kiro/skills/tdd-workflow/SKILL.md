---
name: "TDD Workflow"
version: "1.0.0"
description: "Test-Driven Development: Red-Green-Refactor cycle, test-first approach, coverage targets"
tags:
  - tdd
  - testing
  - red-green-refactor
  - test-first
---

# TDD Workflow

## Kiedy używać
Przy implementacji nowej funkcjonalności lub naprawie bugów. Aktywuj ten skill gdy:
- Zaczynasz pisać nową funkcję, klasę lub moduł
- Naprawiasz buga (najpierw napisz test reprodukujący)
- Refaktoryzujesz kod i chcesz mieć safety net
- Chcesz osiągnąć coverage 80%+

## Instrukcje
1. **RED**: Napisz failing test — test opisuje oczekiwane zachowanie, jeszcze nie ma implementacji
2. **GREEN**: Napisz minimalny kod aby test przeszedł — nie optymalizuj, nie upiększaj
3. **REFACTOR**: Popraw jakość kodu zachowując zielone testy — wydziel funkcje, popraw nazwy
4. **REPEAT**: Powtórz cykl dla następnego wymagania
5. **Coverage target**: dąż do 80%+ pokrycia, ale nie testuj getterów/setterów
6. **Test naming**: opisz CO testujesz i JAKI wynik oczekujesz: `should return empty array when no items match`
7. **Arrange-Act-Assert**: każdy test ma 3 sekcje — przygotowanie, akcja, asercja
8. **One assertion per test**: jeden test sprawdza jedną rzecz (logicznie, nie dosłownie)

## Przykłady

```typescript
// 1. RED — failing test
describe('calculateDiscount', () => {
  it('should return 15% for premium users with 2+ years', () => {
    const user = { isPremium: true, years: 3 };
    expect(calculateDiscount(user)).toBe(15);
  });

  it('should return 0 for non-premium users', () => {
    const user = { isPremium: false, years: 5 };
    expect(calculateDiscount(user)).toBe(0);
  });
});

// 2. GREEN — minimal implementation
function calculateDiscount(user: { isPremium: boolean; years: number }): number {
  if (!user.isPremium) return 0;
  if (user.years >= 2) return 15;
  return 5;
}

// 3. REFACTOR — extract constants
const PREMIUM_THRESHOLD_YEARS = 2;
const DISCOUNT_HIGH = 15;
const DISCOUNT_LOW = 5;
```

```python
# Bug fix TDD: najpierw test reprodukujący buga
def test_handles_empty_string_input():
    """Bug #123: crash when input is empty string."""
    result = parse_config("")
    assert result == {}
```

## Anty-wzorce
- Pisanie implementacji przed testami (to nie jest TDD)
- Pisanie wielu testów naraz zamiast jednego na raz
- Testowanie implementacji zamiast zachowania (np. sprawdzanie prywatnych metod)
- Testy zależne od siebie (kolejność wykonania nie powinna mieć znaczenia)
- Mockowanie wszystkiego — testuj prawdziwe zachowanie gdzie to możliwe
- Ignorowanie fazy REFACTOR — to kluczowa część cyklu
- Testowanie trywialnego kodu (gettery, settery, proste mappery)
- Testy bez asercji lub z `expect(true).toBe(true)`
