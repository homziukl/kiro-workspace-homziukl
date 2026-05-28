---
name: "Investor Materials"
version: "1.0.0"
description: "Pitch decks, one-pagers, memos, and financial models"
tags:
  - pitch-deck
  - fundraising
  - investor
  - financial-model
  - startup
---

# Investor Materials

## Kiedy używać
Przy przygotowywaniu materiałów dla inwestorów. Aktywuj gdy:
- Tworzysz pitch deck (prezentację dla inwestorów)
- Piszesz one-pager (jednostronicowe podsumowanie)
- Przygotowujesz investment memo
- Budujesz model finansowy (financial model)
- Formatujesz dane traction/metrics

## Instrukcje
1. **Pitch deck structure** (10-15 slajdów): Cover → Problem → Solution → Market (TAM/SAM/SOM) → Product/Demo → Business Model → Traction → Competition → Team → Financials → Ask
2. **One-pager format**: nagłówek z logo + tagline, problem (2 zdania), solution (2 zdania), market size, traction highlights, team (zdjęcia + 1-liner), ask (kwota + przeznaczenie)
3. **Investment memo**: 2-4 strony. Executive summary → Company overview → Market opportunity → Product → Traction → Team → Financials → Risks → Terms
4. **Financial model**: 3-5 lat projekcji. Revenue model (MRR/ARR), unit economics (CAC, LTV, LTV/CAC ratio), burn rate, runway. Bottom-up, nie top-down
5. **Traction slide**: metryki w formacie "X → Y w Z miesięcy". Wykres up-and-to-the-right. MRR, users, growth rate %, retention
6. **Ask slide**: konkretna kwota, przeznaczenie (hiring 40%, product 30%, marketing 20%, ops 10%), milestone'y które osiągniesz z tą rundą
7. **Design**: minimalistyczny, dużo white space. Max 3 kolory. Jeden font. Dane > tekst. Każdy slajd = 1 message
8. **Storytelling**: problem → ból klienta (cytaty) → "a gdyby..." → rozwiązanie → dowody że działa → wizja przyszłości
9. **Unit economics**: CAC (Customer Acquisition Cost), LTV (Lifetime Value), LTV/CAC > 3x, payback period < 12 miesięcy
10. **Appendix**: szczegółowe dane, dodatkowe metryki, bios zespołu — dla inwestorów którzy chcą deep dive

## Przykłady

```markdown
# Pitch Deck — struktura slajdów

## Slajd 1: Cover
Logo + Tagline (max 8 słów)
"AI-powered code review for engineering teams"

## Slajd 2: Problem
"Engineering teams waste 15h/week on code review"
- 67% of developers say CR is their biggest bottleneck (źródło)
- Average PR wait time: 24h → delayed releases

## Slajd 3: Solution
Demo screenshot + 3 key benefits
"Automated code review in < 5 minutes"

## Slajd 7: Traction
| Metric | 6 months ago | Today | Growth |
|--------|-------------|-------|--------|
| MRR | $12K | $85K | +608% |
| Customers | 45 | 320 | +611% |
| NRR | - | 135% | - |

## Slajd 11: The Ask
"Raising $3M Seed"
- 40% Engineering (hire 5 engineers)
- 30% Sales (first 3 AEs)
- 20% Marketing (content + events)
- 10% Operations
→ Milestone: $500K MRR in 18 months
```

```markdown
# One-Pager Template

**[Logo] Company Name** — Tagline

**Problem:** [2 zdania opisujące ból klienta]
**Solution:** [2 zdania opisujące produkt]
**Market:** TAM $X mld → SAM $Y mld → SOM $Z mln
**Traction:** $XK MRR, Y customers, Z% MoM growth
**Team:** [Imię] (CEO, ex-Google), [Imię] (CTO, ex-Stripe)
**Raising:** $XM [stage] for [18-month milestones]
```

## Anty-wzorce
- Zbyt dużo tekstu na slajdzie — inwestor skanuje, nie czyta. Max 6 linii
- Brak konkretnych liczb — "szybko rosnący rynek" zamiast "$45B, +23% CAGR"
- Top-down market sizing — "weźmiemy 1% rynku $100B" nie jest wiarygodne
- Brak competition slide — inwestor wie że konkurencja istnieje, pokaż differentiation
- Vanity metrics — "1M downloads" bez retention/revenue jest bezwartościowe
- Financial model bez assumptions — skąd te liczby? Pokaż drivers
- Ask bez milestone'ów — "potrzebujemy $5M" bez planu co osiągniesz
