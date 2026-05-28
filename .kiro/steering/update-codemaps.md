---
inclusion: manual
description: "Token-lean architecture documentation: codemaps, diff detection"
---

# Update Codemaps — generowanie token-lean dokumentacji architektury

## Workflow

### Krok 1: Skanowanie struktury projektu
1. Zidentyfikuj typ projektu (monorepo, single app, library, microservice)
2. Znajdź wszystkie katalogi źródłowe (src/, lib/, app/, packages/)
3. Zmapuj entry points (main.ts, index.ts, app.py, main.go)

### Krok 2: Generowanie codemaps
Utwórz/zaktualizuj codemaps w `docs/CODEMAPS/`:

| Plik | Zawartość |
|------|-----------|
| `architecture.md` | High-level diagram, service boundaries, data flow |
| `backend.md` | API routes, middleware chain, service → repository mapping |
| `frontend.md` | Page tree, component hierarchy, state management flow |
| `data.md` | Database tables, relationships, migration history |
| `dependencies.md` | External services, third-party integrations |

### Format codemap (token-lean)

```
# Backend Architecture
## Routes
POST /api/users → UserController.create → UserService.create → UserRepo.insert
GET  /api/users/:id → UserController.get → UserService.findById

## Key Files
src/services/user.ts (business logic, 120 lines)
src/repos/user.ts (database access, 80 lines)
```

### Krok 3: Diff Detection
- Jeśli poprzednie codemaps istnieją: oblicz % zmian
- Zmiany > 30%: pokaż diff, czekaj na akceptację
- Zmiany <= 30%: aktualizuj in place

### Krok 4: Metadata
Dodaj nagłówek freshness: `<!-- Generated: YYYY-MM-DD | Files scanned: N | Token estimate: ~N -->`

## Wskazówki
- Focus na high-level structure, nie implementation details
- Preferuj file paths i function signatures nad full code blocks
- Każdy codemap < 1000 tokenów
- Uruchamiaj po major feature additions lub refactoring sessions
