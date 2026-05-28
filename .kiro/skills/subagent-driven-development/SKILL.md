---
name: "Subagent-Driven Development"
version: "1.0.0"
description: "Dispatch independent subagents for tasks with code review checkpoints between iterations"
tags:
  - development
  - subagents
  - orchestration
  - workflow
---

# Subagent-Driven Development

## Kiedy używać
- Implementacja złożonej funkcjonalności z wieloma komponentami
- Rapid development z kontrolowaną jakością
- Gdy potrzebujesz code review między iteracjami
- Parallel development wielu niezależnych modułów

## Instrukcje
1. Dekomponuj zadanie na niezależne podzadania
2. Dla każdego podzadania: dispatch subagent z jasnym scope
3. Po każdej iteracji: code review checkpoint
   - Sprawdź jakość kodu
   - Weryfikuj zgodność z wymaganiami
   - Identyfikuj problemy przed kontynuacją
4. Merge wyników z review feedback
5. Powtórz aż do completion

### Checkpoint Protocol
Po każdym subagent completion:
- [ ] Kod kompiluje się bez błędów
- [ ] Testy przechodzą
- [ ] Brak security issues
- [ ] Zgodność z coding standards
- [ ] Dokumentacja zaktualizowana

## Przykłady
Task: "Dodaj user authentication"
→ Subagent 1: Database schema + migrations
→ CHECKPOINT: review schema
→ Subagent 2: Auth middleware + JWT
→ CHECKPOINT: review security
→ Subagent 3: Login/Register endpoints
→ CHECKPOINT: review API design
→ Subagent 4: Tests
→ FINAL REVIEW

## Anty-wzorce
- Brak checkpointów (code review dopiero na końcu)
- Zbyt duże podzadania (trudne do review)
- Brak jasnego scope per subagent
