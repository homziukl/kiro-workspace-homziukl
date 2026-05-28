---
inclusion: manual
description: "Generowanie skills z git history: analiza commitów, SKILL.md"
---

# Skill Create — generowanie skills z git history

## Workflow
1. Przeanalizuj historię commitów: `git log --oneline -50`
2. Zidentyfikuj powtarzające się wzorce (np. "zawsze dodajemy testy", "zawsze walidujemy input")
3. Pogrupuj wzorce po domenie (testing, security, API design, etc.)
4. Dla każdej grupy wygeneruj SKILL.md w formacie agentskills.io
5. Waliduj: czy skill jest samowystarczalny? Czy ma sekcje: Kiedy używać, Instrukcje, Przykłady, Anty-wzorce?
6. Zapisz w `.kiro/skills/{nazwa-skilla}/SKILL.md`
