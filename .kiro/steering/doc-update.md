---
inclusion: manual
description: "Aktualizacja dokumentacji: README, API docs, docstrings, changelog"
---

# Doc Update — aktualizacja dokumentacji

## Proces

### 1. Identyfikacja outdated dokumentacji
- Porównaj dokumentację z aktualnym kodem
- Sprawdź: zmienione API, usunięte funkcje, nowe parametry
- Szukaj: TODO w docs, broken links, nieaktualne przykłady

### 2. Synchronizacja z kodem
- Zaktualizuj opisy funkcji/klas (docstrings)
- Zaktualizuj parametry i typy zwracane
- Zaktualizuj przykłady użycia — muszą działać z aktualnym kodem
- Usuń dokumentację dla usuniętego kodu

### 3. Docstrings
- Każda publiczna funkcja/klasa ma docstring
- Format: opis, parametry, typ zwracany, wyjątki, przykład
- JSDoc dla TypeScript, docstrings dla Python, GoDoc dla Go

### 4. README
- Instalacja — aktualne kroki, wymagania systemowe
- Quick start — minimalny przykład działającego kodu
- Konfiguracja — zmienne środowiskowe, pliki konfiguracyjne
- API reference — link lub inline dokumentacja
- Contributing — jak kontrybuować do projektu

### 5. CHANGELOG
- Format: Keep a Changelog (keepachangelog.com)
- Sekcje: Added, Changed, Deprecated, Removed, Fixed, Security
- Każdy wpis z datą i wersją (semver)

### 6. Weryfikacja
- Sprawdź linki — czy nie są broken
- Sprawdź przykłady kodu — czy się kompilują/uruchamiają
- Sprawdź spójność — czy terminologia jest jednolita
