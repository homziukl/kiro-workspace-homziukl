---
name: "Continuous Learning"
version: "1.0.0"
description: "Pattern extraction, lessons learned, steering updates, knowledge base maintenance"
tags:
  - learning
  - patterns
  - knowledge-base
  - lessons-learned
---

# Continuous Learning

## Kiedy używać
Przy budowaniu bazy wiedzy agenta. Aktywuj ten skill gdy:
- Chcesz wyciągnąć wzorce z aktualnej sesji pracy
- Rozwiązałeś trudny problem i chcesz zapisać wniosek
- Zauważasz powtarzający się pattern w projekcie
- Chcesz zaktualizować steering files o nowe reguły
- Kończysz sesję i chcesz zachować kontekst

## Instrukcje
1. **Pattern extraction**: identyfikuj powtarzające się wzorce w kodzie (min. 3 wystąpienia)
2. **Lessons learned format**: zapisuj w `.kiro/knowledge/lessons.md` z datą, kontekstem, problemem, rozwiązaniem, wnioskiem
3. **Session context**: aktualizuj `.kiro/knowledge/session-context.md` po każdym milestone
4. **Steering updates**: gdy wzorzec jest powtarzalny, zaproponuj dodanie do odpowiedniego steering file
5. **Quality filter**: zapisuj tylko wzorce z wysokim confidence — nie każda obserwacja jest regułą
6. **Categorization**: grupuj lessons po domenie (security, performance, architecture, testing)
7. **Review cycle**: co kilka sesji przeglądaj lessons learned, usuwaj nieaktualne
8. **Knowledge recovery**: na początku sesji sprawdź `.kiro/knowledge/` aby odzyskać kontekst

## Przykłady

```markdown
# Zapis w lessons.md
## 2024-12-15 — Projekt E-commerce, moduł płatności
- **Problem:** Race condition przy równoczesnych płatnościach tego samego zamówienia
- **Rozwiązanie:** Optimistic locking z version column + unique constraint na payment_intent_id
- **Wniosek:** Zawsze używaj optimistic locking dla operacji finansowych, dodaj unique constraint na external ID
```

```markdown
# Session context update
## Aktywny projekt
- Nazwa: E-commerce Platform
- Stack: Next.js 14, Prisma, PostgreSQL, Stripe

## Kluczowe decyzje architektoniczne
- Server Components domyślnie, Client Components tylko dla interaktywności
- Stripe Checkout zamiast custom payment form (PCI compliance)

## Aktywne TODO
- [ ] Dodać webhook handler dla Stripe events
- [ ] Zaimplementować retry logic dla failed payments
```

## Anty-wzorce
- Zapisywanie każdej obserwacji bez filtrowania (szum zamiast sygnału)
- Brak daty i kontekstu w lessons learned (nie wiadomo kiedy i dlaczego)
- Nigdy nie przeglądanie zapisanych lessons (martwa baza wiedzy)
- Aktualizacja steering files bez potwierdzenia użytkownika
- Zapisywanie wniosków specyficznych dla jednego projektu jako reguł globalnych
- Brak session context (utrata kontekstu między sesjami)
