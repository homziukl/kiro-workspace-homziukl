---
name: "Sharp Edges"
version: "1.0.0"
description: "Identify error-prone APIs, dangerous configurations, and footgun designs. From Trail of Bits."
tags:
  - security
  - api-safety
  - footguns
  - trail-of-bits
---

# Sharp Edges Detection (Trail of Bits)

## Kiedy używać
- Review API design pod kątem łatwości popełnienia błędów
- Identyfikacja "footgun" patterns w kodzie
- Audit bibliotek i frameworków pod kątem dangerous defaults
- Szukanie error-prone configurations

## Instrukcje
1. Zidentyfikuj dangerous API patterns:
   - Funkcje z side effects które wyglądają jak pure functions
   - APIs gdzie kolejność argumentów jest łatwa do pomylenia
   - Metody które cicho ignorują błędy
   - Implicit type coercion (JavaScript `==` vs `===`)
2. Sprawdź dangerous configurations:
   - `eval()`, `exec()`, `Function()` — code injection
   - `dangerouslySetInnerHTML` (React) — XSS
   - `pickle.loads()` (Python) — arbitrary code execution
   - `yaml.load()` bez `Loader=SafeLoader` — code execution
3. Zidentyfikuj footgun designs:
   - Mutable default arguments (Python)
   - Shared mutable state between requests
   - Race conditions w async code
   - Integer overflow w calculations

## Przykłady
```python
# SHARP EDGE: yaml.load without SafeLoader
data = yaml.load(user_input)  # Arbitrary code execution!
# SAFE:
data = yaml.safe_load(user_input)
```

## Anty-wzorce
- Ignorowanie "it works" bez sprawdzenia edge cases
- Używanie `eval()` "bo jest wygodne"
- Brak type checking w dynamicznie typowanych językach
