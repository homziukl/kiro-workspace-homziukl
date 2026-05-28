---
name: "Ask Questions If Underspecified"
version: "1.0.0"
description: "Clarify requirements before implementing. Avoid assumptions, ask targeted questions. From Trail of Bits."
tags:
  - requirements
  - clarification
  - planning
  - trail-of-bits
---

# Ask Questions If Underspecified

## Kiedy używać
- Wymagania są niejasne lub niekompletne
- Zadanie ma wiele możliwych interpretacji
- Brak informacji o edge cases, error handling, security requirements
- Przed rozpoczęciem implementacji złożonej funkcjonalności

## Instrukcje
1. Przeczytaj wymagania i zidentyfikuj luki:
   - Co nie jest zdefiniowane? (edge cases, error handling, auth)
   - Co jest dwuznaczne? (wiele interpretacji)
   - Co jest założone ale nie powiedziane? (implicit requirements)
2. Sformułuj pytania:
   - Konkretne, nie ogólne ("Czy user bez uprawnień powinien widzieć 403 czy 404?" nie "Jak obsłużyć błędy?")
   - Pogrupowane po temacie (auth, data, UI, performance)
   - Z sugerowanymi opcjami (A lub B, nie open-ended)
3. Zapytaj ZANIM zaczniesz implementować
4. Dokumentuj odpowiedzi jako acceptance criteria

## Przykłady
Zamiast: "Zaimplementuję to tak jak myślę że powinno działać"
Lepiej: "Mam 3 pytania zanim zacznę:
1. Czy endpoint wymaga auth? Jeśli tak, jakie role mają dostęp?
2. Co się dzieje gdy input jest pusty — 400 Bad Request czy default value?
3. Czy potrzebujemy paginacji? Jeśli tak, offset-based czy cursor-based?"

## Anty-wzorce
- Zakładanie odpowiedzi bez pytania
- Pytania zbyt ogólne ("Jak to ma działać?")
- Implementowanie i pytanie potem
- Ignorowanie edge cases
