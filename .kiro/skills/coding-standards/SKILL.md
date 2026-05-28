---
name: "Coding Standards"
version: "1.0.0"
description: "Universal coding standards: naming, formatting, file organization, error handling"
tags:
  - coding-standards
  - best-practices
  - clean-code
  - formatting
---

# Coding Standards

## Kiedy używać
Przy pisaniu lub review dowolnego kodu — niezależnie od języka programowania. Aktywuj ten skill gdy:
- Tworzysz nowe pliki, funkcje lub klasy
- Robisz code review
- Refaktoryzujesz istniejący kod
- Chcesz sprawdzić zgodność z konwencjami projektu

## Instrukcje
1. **Nazewnictwo**: camelCase (JS/TS), snake_case (Python), PascalCase (klasy/komponenty), UPPER_SNAKE_CASE (stałe)
2. **Funkcje**: max 30-40 linii, jedna odpowiedzialność (Single Responsibility Principle)
3. **Pliki**: max 200-400 linii (800 absolutne max), jeden komponent/klasa per plik
4. **Nesting**: max 3 poziomy zagnieżdżenia — używaj early return do spłaszczania logiki
5. **Error handling**: zawsze obsługuj błędy jawnie, nigdy nie ignoruj wyjątków
6. **Immutability**: twórz nowe obiekty zamiast mutować istniejące — spread operator, map/filter/reduce
7. **Importy**: grupuj w kolejności: zewnętrzne → wewnętrzne → relatywne → typy
8. **Komentarze**: pisz po angielsku, wyjaśniaj DLACZEGO (nie CO — kod sam mówi co robi)
9. **Boolean naming**: zaczynaj od is/has/can/should (np. `isActive`, `hasPermission`)
10. **Named exports**: preferuj named exports nad default exports

## Przykłady

```typescript
// GOOD: immutable update
const updated = { ...user, name: 'New Name' };
const filtered = items.filter(item => item.active);

// BAD: mutation
user.name = 'New Name';
items.splice(index, 1);
```

```typescript
// GOOD: early return (flat structure)
function getDiscount(user: User): number {
  if (!user.isPremium) return 0;
  if (user.years < 2) return 5;
  return 15;
}

// BAD: deep nesting
function getDiscount(user: User): number {
  if (user.isPremium) {
    if (user.years >= 2) {
      return 15;
    } else {
      return 5;
    }
  } else {
    return 0;
  }
}
```

```python
# GOOD: descriptive naming
def calculate_monthly_revenue(transactions: list[Transaction]) -> Decimal:
    return sum(t.amount for t in transactions if t.status == "completed")

# BAD: cryptic naming
def calc(txs):
    return sum(t.a for t in txs if t.s == "c")
```

## Anty-wzorce
- Funkcje dłuższe niż 50 linii
- Nesting głębszy niż 4 poziomy
- Użycie `any` w TypeScript bez uzasadnienia
- Bare `except:` w Python (łapie wszystko, w tym KeyboardInterrupt)
- Ignorowanie błędów: `_ = err` w Go, pusty catch w JS
- Hardcoded wartości zamiast stałych lub konfiguracji
- Mutowanie argumentów funkcji lub stanu globalnego
- `console.log` / `print()` w kodzie produkcyjnym
- Pliki z >800 liniami kodu
