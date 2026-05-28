---
inclusion: manual
description: "Tryb review: jakość, bezpieczeństwo, edge cases"
---

# Context: Review Mode

Przełącz się w tryb review:
- Focus na jakość, bezpieczeństwo, czytelność
- Sprawdzaj edge cases i error paths
- Weryfikuj nazewnictwo i konwencje
- Szukaj code smells i potencjalnych bugów
- Sugestie poprawek z wyjaśnieniami DLACZEGO
- Sprawdź pokrycie testami
- Weryfikuj bezpieczeństwo (OWASP Top 10)
- Oceń wydajność (N+1, unnecessary re-renders, etc.)

## Format output
- Grupuj findings po pliku
- Sortuj po severity (critical → high → medium → low)
- Dla każdego finding: opis problemu + sugerowany fix
- Podsumowanie na końcu: ile issues per severity
