---
inclusion: always
---

# Integracja z Mapą Myśli

## Plik mapy
Każdy projekt ma plik `mapa-mysli/public/mindmap.json` — to źródło prawdy o strukturze mapy myśli.

## Protokół pracy

### Odczyt mapy (przed pracą)
Przed rozpoczęciem pracy nad projektem przeczytaj `mapa-mysli/public/mindmap.json` żeby zrozumieć:
- Jakie elementy są zaplanowane (węzły)
- Jakie są zależności (połączenia)
- Co jest ukończone (status: done)
- Co jest zablokowane (status: blocked)

### Aktualizacja mapy (po pracy)
Po zakończeniu zadania zaktualizuj `mapa-mysli/public/mindmap.json`:
1. Przeczytaj aktualny plik
2. Dodaj nowe węzły dla nowych plików/komponentów
3. Zaktualizuj status istniejących węzłów
4. Zapisz plik z `lastUpdatedBy: "kiro"` i aktualnym timestamp

### Format węzła w JSON
```json
{
  "id": "uuid",
  "parentId": "parent-uuid-or-null",
  "title": "Nazwa",
  "description": "Opis",
  "position": { "x": 0, "y": 0 },
  "category": "feature|bug|task|idea",
  "status": "active|done|blocked",
  "backgroundColor": "#hex",
  "textColor": "#hex",
  "shape": "rounded",
  "nodeWidth": 160,
  "nodeHeight": 40,
  "tags": [],
  "priority": 0
}
```

### Dodawanie węzła
Aby dodać węzeł, dodaj go do `nodes` z unikalnym UUID i ustaw `parentId` na ID rodzica:
```json
{
  "nodes": {
    "existing-id": { ... },
    "new-uuid": {
      "id": "new-uuid",
      "parentId": "existing-id",
      "title": "Nowy komponent",
      "status": "active",
      "category": "feature",
      ...
    }
  }
}
```

### Dodawanie połączenia
Dodaj edge do `edges` z `sourceId` (rodzic) i `targetId` (dziecko):
```json
{
  "edges": {
    "edge-uuid": {
      "id": "edge-uuid",
      "sourceId": "parent-id",
      "targetId": "child-id",
      "color": "#3498db",
      "label": null
    }
  }
}
```

## Wizualizacja — komenda "odpal visual map"
Gdy użytkownik napisze "odpal visual map", "odpal mapę" lub podobne:
1. Uruchom serwer: `cd mapa-mysli && npm run dev`
2. Podaj link: **http://localhost:5173/**
3. Mapa automatycznie załaduje `mindmap.json` z folderu projektu

Gdy użytkownik napisze "odpal visual map [nazwa-projektu]":
1. Sprawdź czy projekt ma `mindmap.json` w swoim folderze
2. Skopiuj go do `mapa-mysli/public/mindmap.json`
3. Uruchom serwer i podaj link

## Auto-zapis
Aplikacja ma endpoint `/api/save` — kliknięcie 💾 Zapisz w toolbarze automatycznie zapisuje mapę do `mapa-mysli/public/mindmap.json` bez pobierania pliku.

## Automatyczna aktualizacja
Przy każdym nowym pliku/komponencie/spec dodanym do projektu:
1. Przeczytaj `mapa-mysli/public/mindmap.json`
2. Dodaj odpowiedni węzeł
3. Zapisz plik
4. Poinformuj użytkownika o aktualizacji
