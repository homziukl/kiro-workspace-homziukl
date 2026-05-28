---
name: "Cost-Benefit Analysis"
version: "1.0.0"
description: "ROI calculation, NPV/IRR analysis, payback period, sensitivity analysis, and decision matrices"
tags:
  - cost-benefit-analysis
  - roi
  - npv
  - irr
  - payback-period
  - sensitivity-analysis
  - decision-matrix
  - investment-analysis
---

# Cost-Benefit Analysis

## Kiedy używać
Aktywuj ten skill gdy:
- Oceniasz opłacalność inwestycji, projektu lub inicjatywy
- Obliczasz ROI (Return on Investment) dla business case
- Przeprowadzasz NPV/IRR analysis dla wieloletnich projektów
- Określasz payback period dla CapEx lub nowej technologii
- Budujesz decision matrix do porównania alternatyw
- Przygotowujesz financial justification dla leadership review

## Instrukcje

### ROI Calculation
1. Simple ROI: (Net Benefit - Cost) / Cost × 100%
2. Annualized ROI: ((1 + ROI)^(1/years) - 1) × 100%
3. Include ALL costs: direct, indirect, opportunity cost, transition costs
4. Include ALL benefits: revenue increase, cost savings, productivity gains, risk reduction
5. Quantify intangibles where possible: employee satisfaction → retention → hiring cost savings
6. Time horizon: match to project lifecycle — typically 3-5 years

### NPV (Net Present Value)
1. Formula: NPV = Σ(Cash Flow_t / (1 + r)^t) for t = 0 to n
2. Discount rate (r): company's WACC or hurdle rate — typically 8-15%
3. NPV > 0: project creates value — accept
4. NPV < 0: project destroys value — reject (unless strategic)
5. Terminal value: for ongoing benefits beyond forecast period
6. Real vs nominal: use consistent inflation treatment

### IRR (Internal Rate of Return)
1. Definition: discount rate that makes NPV = 0
2. IRR > hurdle rate: project is acceptable
3. Multiple IRRs: possible with non-conventional cash flows — use MIRR instead
4. MIRR (Modified IRR): assumes reinvestment at WACC, not at IRR
5. Comparison: use NPV for mutually exclusive projects, IRR for independent projects

### Payback Period
1. Simple payback: time to recover initial investment from cash flows
2. Discounted payback: same but using discounted cash flows
3. Typical thresholds: <2 years (strong), 2-3 years (acceptable), >3 years (needs justification)
4. Limitation: ignores cash flows after payback — always pair with NPV

### Sensitivity Analysis
1. One-at-a-time: vary each input ±10-20%, observe NPV/IRR change
2. Tornado diagram: rank inputs by impact on output — focus on top 3-5 drivers
3. Breakeven analysis: at what value of key input does NPV = 0?
4. Scenario analysis: combine multiple input changes (best/base/worst)
5. Monte Carlo: assign probability distributions to inputs → simulate 10,000+ outcomes

### Decision Matrix
1. Define criteria: cost, benefit, risk, timeline, strategic fit, feasibility
2. Weight criteria: distribute 100 points across criteria based on importance
3. Score alternatives: 1-5 or 1-10 scale for each criterion
4. Weighted score: weight × score for each criterion → sum per alternative
5. Sensitivity check: does the winner change if weights shift by ±10%?
6. Document rationale: why each score was assigned — traceability

### Business Case Structure
1. Executive summary: recommendation, key numbers (NPV, ROI, payback)
2. Problem statement: what problem are we solving, what's the cost of inaction
3. Alternatives considered: at least 3 options including "do nothing"
4. Cost analysis: one-time costs, recurring costs, by year
5. Benefit analysis: quantified benefits, by year, with assumptions
6. Risk assessment: key risks, probability, impact, mitigation
7. Recommendation: preferred option with supporting analysis

## Przykłady

### NPV/IRR calculation
```python
import numpy as np

def calculate_npv_irr(cash_flows, discount_rate=0.10):
    """
    Calculate NPV and IRR for a series of cash flows.
    cash_flows[0] is initial investment (negative), rest are annual returns.
    """
    npv = np.npv(discount_rate, cash_flows) if hasattr(np, 'npv') else sum(
        cf / (1 + discount_rate) ** t for t, cf in enumerate(cash_flows)
    )
    irr = np.irr(cash_flows) if hasattr(np, 'irr') else None

    payback = None
    cumulative = 0
    for t, cf in enumerate(cash_flows):
        cumulative += cf
        if cumulative >= 0 and payback is None:
            payback = t

    return {
        'NPV': round(npv, 2),
        'IRR': round(irr * 100, 2) if irr else 'N/A',
        'Payback_Years': payback,
        'Total_Return': round(sum(cash_flows), 2)
    }

# Example: $500K investment, 5 years of returns
result = calculate_npv_irr([-500000, 120000, 150000, 180000, 160000, 140000])
```

### Decision matrix template
```
## Decision Matrix — [Project/Initiative Name]

| Criteria           | Weight | Option A | Score A | Option B | Score B | Option C | Score C |
|--------------------|--------|----------|---------|----------|---------|----------|---------|
| NPV                | 30%    | $XXX     | X/5     | $XXX     | X/5     | $XXX     | X/5     |
| Implementation Risk| 20%    | Low      | X/5     | Medium   | X/5     | High     | X/5     |
| Time to Value      | 20%    | X months | X/5     | X months | X/5     | X months | X/5     |
| Strategic Fit      | 15%    | High     | X/5     | Medium   | X/5     | Low      | X/5     |
| Operational Impact | 15%    | Low      | X/5     | Medium   | X/5     | High     | X/5     |
| **Weighted Total** |**100%**|          |**X.XX** |          |**X.XX** |          |**X.XX** |

**Recommendation:** Option [X] — [rationale]
```

### Sensitivity tornado chart data
```python
def sensitivity_analysis(base_npv, inputs, variation=0.10):
    """Generate tornado chart data by varying each input ±variation."""
    results = []
    for name, base_value, npv_function in inputs:
        low_npv = npv_function(base_value * (1 - variation))
        high_npv = npv_function(base_value * (1 + variation))
        results.append({
            'input': name,
            'low_npv': round(low_npv, 2),
            'high_npv': round(high_npv, 2),
            'range': round(abs(high_npv - low_npv), 2)
        })
    # Sort by impact (range) descending
    return sorted(results, key=lambda x: x['range'], reverse=True)
```

## Anty-wzorce

1. **Cherry-picking benefits**: including only favorable outcomes — fix: include ALL costs and realistic benefit estimates
2. **Ignoring opportunity cost**: not considering what else the money could fund — fix: always include "do nothing" alternative
3. **Sunk cost fallacy**: continuing because "we already invested $X" — fix: evaluate based on future costs/benefits only
4. **Single discount rate**: using same rate for different risk profiles — fix: risk-adjust discount rate per project
5. **Benefits without timeline**: "$1M savings" without specifying when — fix: map benefits to specific years
6. **Ignoring implementation risk**: assuming perfect execution — fix: risk-adjust benefits, add contingency to costs
7. **Analysis paralysis**: over-modeling instead of deciding — fix: set decision deadline, use 80/20 rule
8. **Missing intangibles**: ignoring strategic value, employee morale, brand impact — fix: acknowledge and qualitatively assess even if not quantifiable
