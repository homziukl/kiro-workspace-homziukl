---
name: "Continuous Learning V2"
version: "1.0.0"
description: "Instinct-based learning, confidence scoring, import/export, evolution to skills"
tags:
  - learning
  - instincts
  - confidence-scoring
  - skill-evolution
---

# Continuous Learning V2

## Kiedy używać
Przy zaawansowanym zarządzaniu wiedzą agenta. Aktywuj ten skill gdy:
- Chcesz automatycznie wyciągać wzorce z sesji pracy (instynkty)
- Potrzebujesz ocenić jakość zebranych wzorców (confidence scoring)
- Chcesz importować/eksportować instynkty między projektami
- Chcesz ewoluować instynkty w pełnoprawne skills

## Instrukcje
1. **Instinct extraction**: automatycznie identyfikuj wzorce z sesji — decyzje, preferencje, rozwiązania
2. **Confidence scoring**: oceniaj instynkty 0.0-1.0 (0.0 = jednorazowa obserwacja, 1.0 = potwierdzona reguła)
3. **Threshold**: instynkty z confidence <0.3 — obserwacje, 0.3-0.7 — hipotezy, >0.7 — reguły
4. **Reinforcement**: gdy instynkt się potwierdza, zwiększ confidence; gdy się nie sprawdza, zmniejsz
5. **Clustering**: grupuj powiązane instynkty po domenie (security, testing, architecture)
6. **Evolution**: gdy klaster instynktów ma średni confidence >0.8, zaproponuj generowanie SKILL.md
7. **Import/export**: eksportuj instynkty z confidence >0.5 do pliku JSON, importuj z merge i conflict resolution
8. **Decay**: instynkty nieużywane >30 dni tracą confidence (0.1 per miesiąc)

## Przykłady

```json
// Instinct format
{
  "id": "inst-2024-001",
  "pattern": "Always use parameterized queries for user input",
  "domain": "security",
  "confidence": 0.95,
  "occurrences": 12,
  "lastSeen": "2024-12-15",
  "source": "code-review sessions"
}
```

```markdown
# Evolution: instincts → skill
## Klaster: "Database Query Safety" (avg confidence: 0.87)
- inst-001: Parameterized queries (0.95)
- inst-002: ORM over raw SQL (0.82)
- inst-003: Input length validation before query (0.78)
- inst-004: EXPLAIN ANALYZE for new queries (0.91)

→ Generuj SKILL.md: "database-query-safety"
```

```json
// Export format (filtered by confidence > 0.5)
{
  "version": "2.0",
  "exportDate": "2024-12-15",
  "instincts": [
    { "pattern": "...", "domain": "...", "confidence": 0.85 }
  ]
}
```

## Anty-wzorce
- Brak confidence scoring (wszystkie instynkty traktowane równo)
- Nigdy nie usuwanie instynktów z niskim confidence (szum)
- Import instynktów bez weryfikacji w kontekście projektu
- Ewolucja do skill przy niskim confidence (<0.7)
- Brak decay — stare, nieaktualne instynkty mają wysoki confidence
- Ręczne ustawianie confidence zamiast automatycznego reinforcement
