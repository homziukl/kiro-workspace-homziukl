---
name: "Agile Estimation"
version: "1.0.0"
description: "Story points, T-shirt sizing, Planning Poker, Monte Carlo simulation, and velocity-based capacity planning"
tags:
  - estimation
  - story-points
  - planning-poker
  - monte-carlo
  - velocity
  - agile
  - project-management
---

# Agile Estimation

## Kiedy używać
Aktywuj ten skill gdy:
- Estymujsz backlog items (story points, T-shirt sizing)
- Facilitatujesz Planning Poker session
- Prognozujesz delivery date na podstawie velocity
- Stosujesz Monte Carlo simulation do forecasting
- Planujesz capacity na sprint lub PI
- Porównujesz techniki estymacji dla zespołu

## Instrukcje

### Story Points
1. Relative sizing: compare stories to each other, not absolute hours
2. Fibonacci scale: 1, 2, 3, 5, 8, 13, 21 — gaps grow with uncertainty
3. Reference story: pick a well-understood 3-point story as baseline — all estimates relative to it
4. Factors: complexity, effort, uncertainty — all three contribute to size
5. Team-specific: story points are calibrated per team — never compare across teams
6. Spike: if uncertainty is too high to estimate, create a time-boxed spike (max 1-2 days) first
7. Anything >13 points: break it down — too large to estimate reliably

### T-Shirt Sizing
1. Sizes: XS (trivial), S (small), M (medium), L (large), XL (very large)
2. Best for: roadmap-level estimation, initial backlog sizing, non-technical stakeholders
3. Map to points later: XS=1, S=2, M=5, L=8, XL=13 (team-specific mapping)
4. Quick: faster than story points for large backlogs — good for initial triage
5. Less precise: acceptable for long-term planning, not for sprint commitment

### Planning Poker
1. Each estimator has cards: 1, 2, 3, 5, 8, 13, 21, ?, ☕
2. PO presents story, team asks clarifying questions
3. Everyone reveals cards simultaneously — prevents anchoring bias
4. If consensus: record estimate, move to next story
5. If divergence (>2 card gap): highest and lowest explain reasoning, then re-vote
6. Max 2 rounds per story — if still no consensus, take the higher estimate
7. ? card: "I don't understand enough to estimate" — needs more refinement
8. ☕ card: "I need a break" — respect it, fatigue kills estimation quality

### Monte Carlo Simulation
1. Input: historical throughput data (items completed per sprint/week) — minimum 8-10 data points
2. For each simulation run: randomly sample throughput from historical data for each future period
3. Run 10,000+ simulations to build probability distribution
4. Output: "There is an 85% chance we will complete 40 items by June 15"
5. No estimates needed: uses actual historical data, not guesses
6. Advantages: accounts for variability, provides confidence levels, updates automatically
7. When to use: release planning, roadmap forecasting, "when will it be done?" questions

### Velocity-Based Capacity Planning
1. Velocity = story points completed per sprint (use last 6-8 sprints)
2. Use range: low (worst sprint), average, high (best sprint) — not single number
3. Sprint capacity = velocity × (available days / sprint length) × focus factor
4. Focus factor: account for meetings, support, holidays — typically 0.6-0.8
5. Release forecast: remaining points / average velocity = sprints remaining
6. Buffer: add 20-30% for unknowns — especially for new teams or new domains
7. Reforecast every sprint: update remaining work and velocity, adjust timeline

### #NoEstimates Approach
1. Philosophy: track throughput (items/week) instead of estimating individual items
2. Prerequisite: stories must be roughly similar size — break large items down
3. Forecast: "We complete ~8 items/sprint, 25 items remain → ~3 sprints"
4. Benefits: eliminates estimation meetings, reduces gaming, focuses on flow
5. When it works: mature teams, well-refined backlogs, consistent story sizing
6. When it doesn't: highly variable story sizes, contractual commitments, new teams

## Przykłady

### Planning Poker session
```
## Story: "As a user, I can filter products by price range"

Round 1 votes: Anna=3, Marek=5, Kasia=8, Tomek=5, Piotr=3

Divergence: Kasia (8) explains — "price range needs slider component + API changes"
Piotr (3) explains — "we have a reusable range component, API already supports min/max"

Round 2 votes: Anna=5, Marek=5, Kasia=5, Tomek=5, Piotr=5
Consensus: 5 story points ✅
```

### Monte Carlo forecast
```
## Release Forecast — Feature Set Alpha (32 items remaining)

Historical throughput (last 10 sprints): 6, 8, 7, 5, 9, 7, 8, 6, 7, 8

Monte Carlo results (10,000 simulations):
| Confidence | Sprints Needed | Target Date |
|------------|---------------|-------------|
| 50%        | 4 sprints     | May 10      |
| 70%        | 5 sprints     | May 24      |
| 85%        | 5 sprints     | May 24      |
| 95%        | 6 sprints     | Jun 07      |

Recommendation: Commit to Jun 07 (95% confidence) externally,
target May 24 (85%) internally.
```

## Anty-wzorce

1. **Hours not points**: estimating in hours defeats relative sizing — fix: use Fibonacci story points
2. **Anchoring**: senior dev speaks first, everyone follows — fix: simultaneous reveal in Planning Poker
3. **Precision theater**: debating 5 vs 8 points for 20 minutes — fix: 2 rounds max, take higher if no consensus
4. **Velocity as target**: "we must hit 40 points this sprint" — fix: velocity is descriptive, not prescriptive
5. **Comparing team velocity**: "Team A does 50 points, Team B only 30" — fix: points are team-specific, incomparable
6. **Estimating without understanding**: voting without asking questions — fix: clarify acceptance criteria first
7. **Never re-estimating**: keeping original estimates as scope changes — fix: re-estimate when understanding changes
8. **Single-point forecasts**: "we'll be done May 15" — fix: provide range with confidence levels
