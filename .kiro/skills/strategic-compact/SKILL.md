---
name: "Strategic Compact"
version: "1.0.0"
description: "When to compact context, when NOT to, decision guide for optimal timing"
tags:
  - context-management
  - token-optimization
  - compaction
  - decision-framework
---

# Strategic Compact

## Kiedy używać
Przy zarządzaniu oknem kontekstowym agenta. Aktywuj ten skill gdy:
- Zbliżasz się do limitu tokenów (>80% okna kontekstowego)
- Zakończyłeś fazę research i przechodzisz do implementacji
- Osiągnąłeś milestone i chcesz oczyścić kontekst
- Debugujesz i masz dużo nieistotnych logów w kontekście

## Instrukcje
1. **KIEDY kompaktować**: po zakończeniu research, po osiągnięciu milestone, po debugowaniu, po długim code review
2. **KIEDY NIE kompaktować**: w trakcie implementacji (stracisz nazwy zmiennych, ścieżki, stan), w trakcie debugowania aktywnego buga, przy złożonym refaktorze
3. **Co zachować**: kluczowe decyzje architektoniczne, aktywne TODO, ścieżki plików w edycji, nazwy zmiennych/funkcji
4. **Co usunąć**: raw output z narzędzi, pełne listingi plików (zachowaj tylko relevantne fragmenty), historię prób i błędów
5. **Decision guide**: jeśli >80% kontekstu → kompaktuj; jeśli <60% → nie kompaktuj; 60-80% → oceń czy jesteś mid-implementation
6. **Session persistence**: przed kompaktowaniem zapisz kluczowy kontekst w `.kiro/knowledge/session-context.md`
7. **Incremental**: kompaktuj stopniowo (najstarsze/najmniej relevantne najpierw), nie wszystko naraz

## Przykłady

```markdown
# Decision matrix
| Sytuacja | Kompaktować? | Dlaczego |
|----------|-------------|----------|
| Po research, przed implementacją | ✅ TAK | Research data już przetworzone |
| W trakcie pisania kodu | ❌ NIE | Stracisz kontekst implementacji |
| Po naprawieniu buga | ✅ TAK | Debug logs niepotrzebne |
| Przy refaktorze 5+ plików | ❌ NIE | Potrzebujesz pełnego kontekstu |
| Po code review | ✅ TAK | Feedback już zaaplikowany |
| Przy >80% kontekstu | ✅ TAK | Ryzyko utraty nowych informacji |
```

```markdown
# Pre-compaction checklist
- [ ] Zapisano session-context.md z aktualnymi TODO
- [ ] Zapisano kluczowe decyzje architektoniczne
- [ ] Zanotowano ścieżki plików w aktywnej edycji
- [ ] Nie jestem w trakcie implementacji
```

## Anty-wzorce
- Kompaktowanie w trakcie implementacji (utrata kontekstu = błędy)
- Kompaktowanie wszystkiego naraz (utrata kluczowych informacji)
- Brak zapisu kontekstu przed kompaktowaniem
- Kompaktowanie przy <50% wykorzystania kontekstu (niepotrzebne)
- Nigdy nie kompaktowanie (wyczerpanie okna kontekstowego)
- Kompaktowanie bez decision matrix (losowe decyzje)
