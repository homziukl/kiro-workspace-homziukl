---
inclusion: manual
description: "6-phase multi-service development workflow"
---

# Multi-Workflow — general multi-service development workflow

## 6-Phase Workflow (Research → Ideation → Plan → Execute → Optimize → Review)

### Phase 1: Research & Analysis
1. Zrozum wymagania i zbierz kontekst
2. Oceń kompletność wymagań (0-10)
3. Jeśli score < 7: zadaj pytania wyjaśniające
4. Jeśli score >= 7: kontynuuj

### Phase 2: Solution Ideation
1. Przeanalizuj problem z wielu perspektyw
2. Zaproponuj min. 2 rozwiązania z porównaniem
3. Czekaj na wybór użytkownika

### Phase 3: Detailed Planning
1. Stwórz szczegółowy plan implementacji
2. Zdefiniuj architekturę backend + frontend
3. Zapisz plan do pliku po akceptacji użytkownika

### Phase 4: Implementation
1. Implementuj zgodnie z zatwierdzonym planem
2. Przestrzegaj standardów kodowania projektu
3. Proś o feedback przy kluczowych milestone'ach

### Phase 5: Code Optimization
1. Review bezpieczeństwa (security, performance, error handling)
2. Review UI/UX (accessibility, design consistency)
3. Zintegruj feedback, optymalizuj po potwierdzeniu

### Phase 6: Quality Review
1. Sprawdź kompletność vs plan
2. Uruchom testy
3. Raportuj problemy i rekomendacje
4. Czekaj na finalne potwierdzenie

## Zasady
- Sekwencja faz nie może być pominięta (chyba że użytkownik jawnie instruuje)
- Force stop gdy score < 7 lub użytkownik nie zatwierdza
- Każda faza wymaga potwierdzenia użytkownika przed przejściem dalej
