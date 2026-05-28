---
name: "Negotiation Skills"
version: "1.0.0"
description: "BATNA, ZOPA, Harvard method, anchoring, win-win framing, negotiation preparation"
tags:
  - negotiation
  - batna
  - zopa
  - harvard-method
  - influence
  - win-win
---

# Negotiation Skills

## Kiedy używać
Aktywuj ten skill gdy:
- Przygotowanie do negocjacji (kontrakt, budżet, zasoby, wynagrodzenie)
- Analiza BATNA (Best Alternative to Negotiated Agreement)
- Identyfikacja ZOPA (Zone of Possible Agreement)
- Negocjacje cross-funkcyjne (priorytety, zasoby, timeline)
- Komenda `#negotiate-prep` aktywuje guided preparation workflow

## Instrukcje

### Harvard Negotiation Method (Principled Negotiation)
```
4 Principles:
1. SEPARATE people from the problem
   - Attack the issue, not the person
   - "The timeline is challenging" not "You're being unreasonable"

2. Focus on INTERESTS, not positions
   - Position: "I need 5 more engineers"
   - Interest: "I need to deliver the project by Q3"
   - Ask: "Why do you need that?" / "What would that solve?"

3. Generate OPTIONS for mutual gain
   - Brainstorm before deciding
   - "What if we..." / "Another approach could be..."
   - Expand the pie before dividing it

4. Use objective CRITERIA
   - Market data, benchmarks, precedent, expert opinion
   - "Industry standard for this role is $X-Y range"
   - "Similar projects at other companies took Z months"
```

### BATNA Analysis (Best Alternative to Negotiated Agreement)
```
Your BATNA = what you'll do if this negotiation fails

Steps:
1. List all alternatives if no deal is reached
2. Evaluate each alternative (feasibility, cost, time, risk)
3. Select the best alternative — this is your BATNA
4. Improve your BATNA before negotiating (stronger BATNA = more power)

Example — negotiating vendor contract:
  Alternative 1: Use competitor vendor (higher cost, proven quality)
  Alternative 2: Build in-house (6 months, 3 engineers)
  Alternative 3: Open-source solution + support contract
  BATNA: Alternative 3 (lowest cost, acceptable quality)

Rule: NEVER accept a deal worse than your BATNA
```

### ZOPA (Zone of Possible Agreement)
```
Seller's reservation price: $80K (minimum acceptable)
Buyer's reservation price: $120K (maximum willing to pay)

ZOPA = $80K ——————————————— $120K
       ↑ seller's floor      ↑ buyer's ceiling

If ZOPA exists → deal is possible
If no ZOPA (seller min > buyer max) → no deal possible, walk away

Strategy: discover their reservation price without revealing yours
```

### Negotiation Preparation Template
```markdown
## Negotiation Prep — [Topic] — [Date]

### Context
- What are we negotiating? [scope]
- Who is the counterpart? [name, role, authority level]
- What is the relationship? [ongoing, one-time, power dynamic]

### Interests Analysis
| My Interests (WHY) | Their Likely Interests |
|--------------------|-----------------------|
| [interest 1] | [their interest 1] |
| [interest 2] | [their interest 2] |

### BATNA
- My BATNA: [best alternative if no deal]
- Their likely BATNA: [their best alternative]
- Whose BATNA is stronger? [assessment]

### Anchoring Strategy
- My opening position: [ambitious but defensible]
- My target: [realistic desired outcome]
- My walk-away point: [minimum acceptable]

### Concession Plan
| Priority | Item | Opening | Target | Walk-away |
|----------|------|---------|--------|-----------|
| Must-have | [item] | [position] | [target] | [minimum] |
| Important | [item] | [position] | [target] | [flexible] |
| Nice-to-have | [item] | [position] | [can trade] | [can give up] |

### Potential Trade-offs
- "If you can give me X, I can offer Y"
- "What if we split the difference on Z?"
```

### Anchoring Technique
```
First offer sets the psychological anchor for the entire negotiation.

Rules:
1. Make the first offer when you have good information
2. Anchor ambitiously but within reason (not insulting)
3. Always justify your anchor: "Based on market data, X is appropriate"
4. If they anchor first: counter-anchor, don't negotiate from their number

Example:
  They anchor: "We need this done in 2 weeks"
  Bad response: "We can do 3 weeks" (negotiating from their anchor)
  Good response: "Based on scope, 6 weeks is realistic. Here's why..."
```

### Concession Strategy
```
Rules:
1. Never concede without getting something in return
   "I can reduce the timeline IF we reduce scope"
2. Make concessions smaller over time (signals approaching limit)
   First: -10%, Second: -5%, Third: -2%
3. Label your concessions (make them feel valuable)
   "This is a significant concession for us, but we want to make this work"
4. Keep a concession log — track what you've given and received
```

### Common Negotiation Scenarios
| Scenario | Key Tactic |
|----------|-----------|
| Salary negotiation | Anchor high with market data, negotiate total comp not just base |
| Vendor contract | Multi-year commitment for better rate, benchmark competitors |
| Resource allocation | Frame as business impact, offer trade-offs, escalate with data |
| Timeline negotiation | Scope trade-offs, phased delivery, risk framing |
| Cross-team priority | Shared goals, executive alignment, reciprocity |

## Przykłady

### Example: Resource negotiation prep
```
Context: Need 2 engineers from Platform team for 3 months
My interests: Deliver auth migration by Q3, reduce security risk
Their interests: Platform stability, not losing velocity on their roadmap

BATNA: Hire contractors ($150K) — expensive but possible
Their BATNA: Auth migration delayed → security audit finding stays open

Opening: "We need 2 senior engineers for 4 months"
Target: 2 engineers for 3 months
Walk-away: 1 engineer for 3 months + contractor

Trade-off: "We'll handle Platform on-call during the migration period"
```

## Anty-wzorce

1. **No preparation**: winging it means losing — always prepare BATNA, interests, concession plan
2. **Positional bargaining**: "I want X" / "I want Y" deadlock — focus on interests, not positions
3. **Revealing your walk-away**: counterpart will push you to your limit — keep reservation price private
4. **Making unilateral concessions**: giving without getting signals weakness — always trade
5. **Emotional reactions**: anger or frustration clouds judgment — take a break if emotions rise
6. **Win-lose mindset**: burning bridges for short-term gain — long-term relationships matter more
7. **Accepting the first offer**: first offer is rarely the best — always explore the space
8. **No walk-away point**: without a limit, you'll agree to bad deals — define your minimum before starting
