---
inclusion: manual
description: "Załaduj i dostosuj szablon z knowledge base"
---

# Template — Szablony z Knowledge Base

## Aktywacja
Użytkownik wpisuje `#template` lub `#template [nazwa]` aby załadować szablon.

## Dostępne szablony
| Nazwa | Plik | Opis |
|-------|------|------|
| `pr-description` | `.kiro/knowledge/templates/pr-description.md` | Opis Pull Request |
| `adr` | `.kiro/knowledge/templates/adr.md` | Architecture Decision Record |
| `rfc` | `.kiro/knowledge/templates/rfc.md` | Request for Comments |
| `postmortem` | `.kiro/knowledge/templates/postmortem.md` | Postmortem incydentu |
| `one-on-one` | `.kiro/knowledge/templates/one-on-one.md` | Notatki z 1:1 |
| `sprint-review` | `.kiro/knowledge/templates/sprint-review.md` | Sprint Review |
| `project-kickoff` | `.kiro/knowledge/templates/project-kickoff.md` | Kickoff projektu |

## Workflow
1. Jeśli użytkownik podał nazwę → załaduj odpowiedni szablon
2. Jeśli nie podał → pokaż listę dostępnych szablonów i zapytaj
3. Po załadowaniu szablonu:
   - Wypełnij metadata (data, autor, zespół)
   - Zapytaj o kontekst specyficzny dla szablonu
   - Wygeneruj wypełniony dokument
   - Zaproponuj dostosowania

## Customizacja
- Użytkownik może poprosić o modyfikację sekcji
- Szablon można zapisać jako nowy plik w projekcie
- Można dodać własne szablony do `.kiro/knowledge/templates/`
