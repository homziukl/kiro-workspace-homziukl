---
name: "Configure ECC"
version: "1.0.0"
description: "Interactive installation/configuration wizard for agent setup"
tags:
  - configuration
  - setup
  - wizard
  - installation
  - onboarding
---

# Configure ECC

## Kiedy używać
Przy konfiguracji i instalacji środowiska agenta. Aktywuj gdy:
- Inicjalizujesz nowy projekt z konfiguracją `.kiro/`
- Konfigurujesz skills, steering files, hooks i agentów
- Wykrywasz konflikty między istniejącą a nową konfiguracją
- Wybierasz komponenty do zainstalowania (selective install)
- Walidujesz poprawność konfiguracji

## Instrukcje

### Workflow instalacji

1. **Detekcja istniejącej konfiguracji**:
   - Sprawdź czy `.kiro/` istnieje
   - Jeśli tak: porównaj wersje, wykryj konflikty
   - Zaproponuj: merge (zachowaj oba), overwrite (nadpisz), skip (pomiń)

2. **Wybór języka**:
   - Zapytaj o preferowany język odpowiedzi (polski/angielski)
   - Ustaw w steering files

3. **Wybór komponentów**:
   - Core (zawsze): steering files, coding-standards, security
   - Skills (wybierz): lista dostępnych skills z opisami
   - Hooks (wybierz): lista dostępnych hooks z opisami
   - Agents (wybierz): lista dostępnych agentów z opisami

4. **Konfiguracja per-projekt**:
   - Wykryj tech stack (package.json, go.mod, requirements.txt, pom.xml)
   - Zaproponuj odpowiednie skills i steering files
   - Wygeneruj project-specific skill jeśli potrzebny

5. **Walidacja**:
   - Sprawdź poprawność YAML/JSON w plikach konfiguracyjnych
   - Sprawdź czy wszystkie referencje (skill names, hook IDs) są poprawne
   - Raportuj warnings i errors

### Merge strategy

| Sytuacja | Akcja |
|----------|-------|
| Nowy plik, nie istnieje | Utwórz |
| Istniejący plik, identyczny | Pomiń |
| Istniejący plik, różny | Zapytaj: merge/overwrite/skip |
| Istniejący plik, custom (user-modified) | Zachowaj user version, zaproponuj diff |

## Przykłady

```markdown
# Przykład interakcji z wizardem

## Krok 1: Detekcja
> Wykryłem istniejącą konfigurację .kiro/ z 12 steering files i 8 skills.
> Wersja: 1.5.0. Najnowsza: 1.7.0.
> 3 pliki wymagają aktualizacji, 15 nowych plików do dodania.

## Krok 2: Wybór
> Które komponenty chcesz zainstalować?
> [x] Core steering files (wymagane)
> [x] Skills: golang-patterns, golang-testing (wykryto go.mod)
> [x] Skills: docker-patterns (wykryto Dockerfile)
> [ ] Skills: django-patterns (nie wykryto manage.py)
> [x] Hooks: lint-on-save, type-check-on-save
> [ ] Hooks: tdd-guard (opcjonalny)

## Krok 3: Konflikty
> Plik .kiro/steering/coding-standards.md różni się od nowej wersji.
> Opcje:
> 1. Merge — zachowaj Twoje zmiany + dodaj nowe sekcje
> 2. Overwrite — zastąp nową wersją
> 3. Skip — zachowaj obecną wersję
> Wybierz [1/2/3]:
```

```bash
# Auto-detection tech stack
detect_stack() {
  [ -f "package.json" ] && echo "node"
  [ -f "go.mod" ] && echo "golang"
  [ -f "requirements.txt" ] && echo "python"
  [ -f "pom.xml" ] && echo "java"
  [ -f "Cargo.toml" ] && echo "rust"
  [ -f "Dockerfile" ] && echo "docker"
  [ -f "terraform.tf" ] && echo "terraform"
}
```

## Anty-wzorce
- Nadpisywanie user-modified plików bez pytania — użytkownik traci swoje customizacje
- Instalowanie wszystkich skills bez selekcji — zbyt dużo kontekstu, spowolnienie
- Brak walidacji po instalacji — uszkodzone pliki konfiguracyjne powodują ciche błędy
- Ignorowanie istniejącego tech stack — instalowanie Django skills w projekcie Go
- Brak wersjonowania konfiguracji — nie wiadomo co się zmieniło między wersjami
