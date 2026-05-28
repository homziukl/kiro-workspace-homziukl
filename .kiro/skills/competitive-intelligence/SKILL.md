---
name: "Competitive Intelligence"
version: "1.0.0"
description: "Analiza konkurencji na poziomie korporacyjnym: market positioning, feature comparison, pricing analysis, SWOT, Porter's Five Forces"
tags:
  - competitive
  - intelligence
  - strategy
  - corporate
  - market
---

# Competitive Intelligence

## Kiedy używać
- Market positioning analysis i strategy planning
- Feature comparison z konkurencją
- Pricing analysis i strategy
- SWOT analysis dla produktu/firmy
- Porter's Five Forces analysis
- Technology stack analysis konkurencji
- Hiring trends analysis (co buduje konkurencja)
- Patent landscape review

## Instrukcje

### Competitive Analysis Framework

#### 1. Competitor Identification
- **Direct competitors**: same product, same market
- **Indirect competitors**: different product, same need
- **Potential competitors**: adjacent markets, big tech expansion
- **Substitute products**: alternative solutions to same problem
- Categorize: Tier 1 (primary threat), Tier 2 (secondary), Tier 3 (emerging)

#### 2. Feature Comparison Matrix
| Feature | Us | Competitor A | Competitor B | Competitor C |
|---------|-----|-------------|-------------|-------------|
| Feature 1 | ✅ Full | ✅ Full | ⚠️ Partial | ❌ None |
| Feature 2 | ⚠️ Beta | ✅ Full | ✅ Full | ⚠️ Partial |
| Feature 3 | ✅ Full | ❌ None | ✅ Full | ✅ Full |
| **Score** | **8/10** | **7/10** | **7/10** | **5/10** |

Legend: ✅ Full support, ⚠️ Partial/Beta, ❌ Not available

#### 3. SWOT Analysis
```
┌─────────────────────┬─────────────────────┐
│     STRENGTHS       │     WEAKNESSES      │
│ (Internal, Positive)│ (Internal, Negative)│
│                     │                     │
│ - [Strength 1]      │ - [Weakness 1]      │
│ - [Strength 2]      │ - [Weakness 2]      │
├─────────────────────┼─────────────────────┤
│   OPPORTUNITIES     │      THREATS        │
│ (External, Positive)│ (External, Negative)│
│                     │                     │
│ - [Opportunity 1]   │ - [Threat 1]        │
│ - [Opportunity 2]   │ - [Threat 2]        │
└─────────────────────┴─────────────────────┘
```

#### 4. Porter's Five Forces
1. **Threat of New Entrants**: barriers to entry (capital, regulation, brand, network effects)
2. **Bargaining Power of Suppliers**: supplier concentration, switching costs, uniqueness
3. **Bargaining Power of Buyers**: buyer concentration, price sensitivity, switching costs
4. **Threat of Substitutes**: alternative solutions, price-performance trade-off
5. **Industry Rivalry**: number of competitors, growth rate, differentiation, exit barriers

Rate each force: Low / Medium / High → overall industry attractiveness

#### 5. Pricing Analysis
| Tier | Us | Comp A | Comp B | Comp C |
|------|-----|--------|--------|--------|
| Free | ✅ | ✅ | ❌ | ✅ |
| Starter | $29/mo | $19/mo | $39/mo | $25/mo |
| Pro | $99/mo | $79/mo | $99/mo | $89/mo |
| Enterprise | Custom | Custom | $299/mo | Custom |

Analysis: positioning (premium vs value), packaging (features per tier), pricing model (per seat, per usage, flat)

#### 6. Technology Stack Analysis
- Frontend: framework, performance (Lighthouse scores), mobile support
- Backend: language, cloud provider, architecture (monolith vs microservices)
- Data: database, analytics, ML/AI capabilities
- Infrastructure: CDN, regions, uptime SLA
- Sources: job postings, tech blogs, GitHub repos, BuiltWith, Wappalyzer

#### 7. Hiring Trends Analysis
- What roles are they hiring for? (indicates strategic direction)
- Where are they hiring? (geographic expansion)
- Seniority distribution (building vs maintaining)
- Tech stack in job descriptions (technology bets)
- Volume trends (growing vs stable vs shrinking)

### Competitive Intelligence Sources
- **Public**: website, blog, press releases, SEC filings, patents
- **Social**: LinkedIn, Twitter, Glassdoor, Reddit
- **Technical**: GitHub, Stack Overflow, tech conferences, job postings
- **Market**: analyst reports (Gartner, Forrester), industry publications
- **Customer**: reviews (G2, Capterra), case studies, testimonials
- **Financial**: revenue estimates, funding rounds, valuation

### Deliverable: Competitive Brief
```markdown
# Competitive Brief: [Competitor Name]

## Overview
- Founded: [Year], HQ: [Location], Employees: [N]
- Funding: [Total raised], Last round: [Amount, Date]
- Revenue: [Estimate], Growth: [YoY %]

## Product
- Core offering: [Description]
- Target market: [Segments]
- Key differentiators: [1-3 points]
- Known weaknesses: [1-3 points]

## Strategy
- Recent moves: [Last 6 months]
- Likely next moves: [Prediction based on signals]
- Threat level: [Low/Medium/High] — [Justification]

## Our Response
- Where we win: [Advantages]
- Where we lose: [Gaps to close]
- Recommended actions: [1-3 specific actions]
```

## Przykłady
```markdown
# SWOT: Our SaaS Product

## Strengths
- 99.99% uptime (industry-leading)
- 40% faster onboarding than competitors
- Strong enterprise customer base (Fortune 500)

## Weaknesses
- Limited mobile experience
- No self-serve analytics
- Higher price point than Tier 2 competitors

## Opportunities
- AI/ML integration (competitors haven't moved yet)
- APAC market expansion (low competition)
- API marketplace (partner ecosystem)

## Threats
- Big Tech entering our space (AWS announced similar product)
- Open-source alternative gaining traction (10K GitHub stars)
- Economic downturn → budget cuts in target segment
```

## Anty-wzorce
- Analysis paralysis: zbieranie danych bez wyciągania wniosków
- Confirmation bias: szukanie tylko danych potwierdzających naszą tezę
- Stale intelligence: competitive brief sprzed 6 miesięcy jest nieaktualny
- Feature-only comparison: ignorowanie UX, support, ecosystem, brand
- Ignoring indirect competitors and substitutes
- No "so what": analysis without recommended actions
- Overestimating competitors (fear) or underestimating them (hubris)
