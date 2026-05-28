---
inclusion: manual
description: "Optymalizacja wydajności: profiling, bottlenecks, benchmarking"
---

# Optimize — optymalizacja wydajności

## Proces

### 1. Mierz — profiling przed optymalizacją
- NIE zgaduj co jest wolne — mierz!
- Frontend: Chrome DevTools Performance, Lighthouse, Web Vitals
- Backend: profiler języka (cProfile, pprof, clinic.js)
- Database: EXPLAIN ANALYZE, slow query log
- Zidentyfikuj metryki bazowe (baseline)

### 2. Identyfikuj bottleneck
- Znajdź najwolniejszy element (nie optymalizuj wszystkiego)
- Zasada 80/20 — 20% kodu odpowiada za 80% czasu
- Sprawdź: CPU-bound vs I/O-bound vs memory-bound

### 3. Planuj optymalizację
- Zaproponuj konkretną zmianę
- Oszacuj oczekiwane przyspieszenie
- Oceń ryzyko (czy zmiana może coś zepsuć?)
- Jedna zmiana na raz — łatwiej mierzyć efekt

### 4. Implementuj
- Minimalna zmiana — nie refaktoruj przy okazji
- Zachowaj czytelność kodu (premature optimization is the root of all evil)
- Dodaj komentarz wyjaśniający DLACZEGO ta optymalizacja

### 5. Mierz ponownie
- Porównaj before/after z tymi samymi danymi testowymi
- Czy przyspieszenie jest znaczące? (>10% to minimum)
- Czy nie pogorszyło się coś innego? (memory, latency)

### 6. Dokumentuj
- Zapisz co zoptymalizowałeś i dlaczego
- Podaj metryki before/after
- Dodaj do ADR jeśli zmiana architektoniczna

## Typowe optymalizacje
- **Caching** — Redis, in-memory, HTTP cache headers
- **Lazy loading** — ładuj dane/komponenty na żądanie
- **Batch processing** — grupuj operacje zamiast N+1
- **Indexing** — dodaj indeksy na często odpytywane kolumny
- **Connection pooling** — reużywaj połączenia do bazy
- **CDN** — statyczne assety bliżej użytkownika
