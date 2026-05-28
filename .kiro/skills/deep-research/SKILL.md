---
name: "Deep Research"
version: "1.0.0"
description: "Execute autonomous multi-step research with source validation and confidence scoring"
tags:
  - research
  - analysis
  - web-search
  - deep-dive
---

# Deep Research

## Kiedy używać
- Analiza rynku, konkurencji, trendów
- Badanie nowych technologii przed adopcją
- Literature review dla technical decisions
- Porównanie rozwiązań z wieloma źródłami

## Instrukcje
### Adaptive Research Process
1. Zdefiniuj pytanie badawcze jasno
2. Zaplanuj strategię: planning-only (jasne query) / intent-planning (niejasne) / unified (collaborative)
3. Multi-hop reasoning (do 5 iteracji):
   - Entity expansion: Paper → Authors → Their other works
   - Concept deepening: Topic → Details → Examples
   - Temporal progression: Current → Historical context
4. Quality scoring per source:
   - Source credibility (0.0-1.0)
   - Coverage completeness
   - Synthesis coherence
   - Minimum threshold: 0.6, Target: 0.8
5. Synthesize findings z attribution

### Research Depth Levels
| Depth | Sources | Time | Best For |
|-------|---------|------|----------|
| Quick | 5-10 | ~2min | Quick facts |
| Standard | 10-20 | ~5min | General research |
| Deep | 20-40 | ~8min | Comprehensive analysis |
| Exhaustive | 40+ | ~10min | Academic-level |

## Przykłady
"Porównaj Next.js vs Remix vs Astro dla e-commerce w 2026"
→ Quick: feature comparison table
→ Deep: performance benchmarks, community size, ecosystem, case studies

## Anty-wzorce
- Poleganie na jednym źródle
- Brak source attribution
- Ignorowanie daty publikacji (outdated info)
- Research bez jasnego pytania
