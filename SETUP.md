# 🚀 Kiro Power Agent — Setup

## English

1. Open this folder in Kiro IDE
2. Type in chat: **setup** (or "run setup", "start", "help", "get started")
3. The agent will guide you through everything step by step

That's it. The agent will:
- Ask for your login, site code, level, and role
- Install Python 3.14 and Node.js 22 (if missing)
- Configure everything for your environment
- Create your personal profile

After setup, type `#tour` to see all capabilities.

---

## Polski

1. Otwórz ten folder w Kiro IDE
2. Napisz w czacie: **setup** (lub "uruchom setup", "start", "pomoc", "konfiguracja")
3. Agent przeprowadzi Cię przez wszystko krok po kroku

To wszystko. Agent automatycznie:
- Zapyta o Twój login, site code, level i rolę
- Zainstaluje Python 3.14 i Node.js 22 (jeśli brak)
- Skonfiguruje środowisko pod Twoje dane
- Utworzy Twój profil użytkownika

Po zakończeniu wpisz `#tour` żeby zobaczyć możliwości.

---

## Deutsch

1. Öffnen Sie diesen Ordner in Kiro IDE
2. Schreiben Sie im Chat: **setup** (oder "einrichten", "hilfe", "starten")
3. Der Agent führt Sie Schritt für Schritt durch alles

---

## Manual alternative

If you prefer to run setup manually:

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1
```

Or with parameters (no interactive questions):

```powershell
powershell -ExecutionPolicy Bypass -File setup.ps1 -Login jkowalsk -Site KTW3 -Level L5 -Role "Ops Manager"
```
