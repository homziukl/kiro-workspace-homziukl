---
name: "Market Research"
version: "1.0.0"
description: "Source-attributed market, competitor, and investor research"
tags:
  - market-research
  - competitive-analysis
  - tam-sam-som
  - swot
  - trends
---

# Market Research

## Kiedy używać
Przy analizie rynku, konkurencji i trendów. Aktywuj gdy:
- Przeprowadzasz analizę konkurencji (competitive analysis)
- Szacujesz rozmiar rynku (TAM/SAM/SOM)
- Tworzysz analizę SWOT
- Badasz trendy rynkowe i technologiczne
- Przygotowujesz dane dla inwestorów lub decydentów

## Instrukcje
1. **Source attribution**: KAŻDA liczba i fakt musi mieć źródło. Format: "Rynek X osiągnął $Y mld w 2024 (Źródło: Gartner, 2024)". Bez źródła = bez wiarygodności
2. **TAM/SAM/SOM**: TAM (Total Addressable Market) = cały rynek. SAM (Serviceable Available Market) = segment który możesz obsłużyć. SOM (Serviceable Obtainable Market) = realistyczny udział w 3-5 lat
3. **Competitive analysis**: matryca porównawcza — wiersze = features, kolumny = konkurenci. Scoring 1-5 lub ✅/❌. Zawsze uwzględnij cenę i target customer
4. **SWOT**: Strengths (wewnętrzne +), Weaknesses (wewnętrzne -), Opportunities (zewnętrzne +), Threats (zewnętrzne -). Max 5 punktów per kategoria
5. **Trend analysis**: identyfikuj 3-5 mega-trendów wpływających na rynek. Podaj dowody (raporty, dane, case studies)
6. **Data visualization**: tabele > tekst dla porównań. Wykresy opisuj słownie gdy nie możesz ich wygenerować
7. **Freshness**: oznaczaj datę każdego źródła. Dane starsze niż 2 lata oznacz jako "⚠️ dane historyczne"
8. **Bottom-up vs Top-down**: preferuj bottom-up estimation (ile klientów × ARPU) nad top-down (% globalnego rynku)
9. **Competitor tiers**: Tier 1 (bezpośredni konkurenci), Tier 2 (częściowo pokrywający się), Tier 3 (potencjalni wchodzący na rynek)
10. **Actionable insights**: każda sekcja kończy się wnioskiem "Co to oznacza dla nas: ..."

## Przykłady

```markdown
# Analiza rynku: Developer Tools SaaS

## TAM/SAM/SOM
| Segment | Wartość | Źródło |
|---------|---------|--------|
| TAM | $45.2 mld (2024) | Gartner, Developer Tools Market Report 2024 |
| SAM | $8.1 mld (CI/CD + Code Review) | IDC, DevOps Tools Forecast 2024 |
| SOM | $120 mln (3-year target, 1.5% SAM) | Bottom-up: 4000 klientów × $2500/mo ARPU |

## Matryca konkurencji
| Feature | My Product | Competitor A | Competitor B |
|---------|-----------|-------------|-------------|
| AI Code Review | ✅ (core) | ✅ (basic) | ❌ |
| CI/CD Integration | ✅ | ✅ | ✅ |
| Self-hosted | ✅ | ❌ | ✅ |
| Pricing (team/mo) | $49 | $79 | $29 |
| Target | SMB-Mid | Enterprise | Solo/SMB |

## SWOT
**Strengths**: AI-first approach, competitive pricing, self-hosted option
**Weaknesses**: mały zespół (8 osób), brak enterprise sales team
**Opportunities**: rosnący rynek AI dev tools (+34% YoY), shift do self-hosted
**Threats**: GitHub Copilot expansion, big tech bundling
```

## Anty-wzorce
- Liczby bez źródeł — "rynek jest wart miliardy" bez konkretów
- Tylko top-down sizing — "weźmiemy 1% rynku" bez uzasadnienia
- Ignorowanie indirect competitors — Notion nie jest CRM, ale kradnie use cases
- Stare dane prezentowane jako aktualne — rynek zmienia się szybko
- SWOT bez priorytetyzacji — 20 punktów w każdej kategorii = brak focusu
- Brak "So what?" — dane bez wniosków i rekomendacji
- Confirmation bias — szukanie tylko danych potwierdzających tezę
