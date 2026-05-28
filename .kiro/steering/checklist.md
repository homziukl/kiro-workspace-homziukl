---
inclusion: manual
description: "Załaduj interaktywną checklistę z knowledge base z śledzeniem postępu"
---

# Checklist — Interaktywne checklisty z Knowledge Base

## Aktywacja
Użytkownik wpisuje `#checklist` lub `#checklist [nazwa]` aby załadować checklistę.

## Dostępne checklisty
| Nazwa | Plik | Opis |
|-------|------|------|
| `production-deployment` | `.kiro/knowledge/checklists/production-deployment.md` | Deployment na produkcję |
| `security-review` | `.kiro/knowledge/checklists/security-review.md` | Security review |
| `code-review` | `.kiro/knowledge/checklists/code-review.md` | Code review |
| `new-hire-onboarding` | `.kiro/knowledge/checklists/new-hire-onboarding.md` | Onboarding nowego pracownika |
| `incident-response` | `.kiro/knowledge/checklists/incident-response.md` | Incident response |
| `release-management` | `.kiro/knowledge/checklists/release-management.md` | Release management |

## Workflow
1. Jeśli użytkownik podał nazwę → załaduj odpowiednią checklistę
2. Jeśli nie podał → pokaż listę dostępnych checklist i zapytaj
3. Po załadowaniu:
   - Wyświetl checklistę z checkboxami
   - Prowadź użytkownika przez każdy punkt
   - Śledź postęp (X/Y ukończone, Z%)
   - Oznaczaj ukończone punkty
4. Na koniec: podsumowanie — co zrobione, co pominięte, co wymaga follow-up

## Śledzenie postępu
- Pokaż progress bar: `[████████░░] 80% (16/20)`
- Grupuj po sekcjach z osobnym postępem
- Flaguj pominięte punkty jako ryzyko
- Zaproponuj follow-up dla nieukończonych

## Customizacja
- Użytkownik może pominąć punkty z uzasadnieniem
- Można dodać własne checklisty do `.kiro/knowledge/checklists/`
