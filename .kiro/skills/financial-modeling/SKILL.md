---
name: "Financial Modeling"
version: "1.0.0"
description: "P&L statements, cash flow projections, budget variance analysis, and scenario modeling"
tags:
  - financial-modeling
  - p-and-l
  - cash-flow
  - budget-variance
  - scenario-modeling
  - finance
  - budgeting
---

# Financial Modeling

## Kiedy używać
Aktywuj ten skill gdy:
- Budujesz model P&L (Profit & Loss) dla organizacji lub projektu
- Projektujesz cash flow projections (przepływy pieniężne)
- Analizujesz budget variance (odchylenia budżetowe) — plan vs actual
- Tworzysz scenario models (best case / base case / worst case)
- Przygotowujesz financial justification dla inwestycji lub headcount request
- Pracujesz z danymi finansowymi w CSV/Excel

## Instrukcje

### P&L Statement Structure
1. Revenue: gross revenue → discounts/returns → net revenue
2. COGS (Cost of Goods Sold): direct labor, materials, shipping
3. Gross Profit: net revenue - COGS → gross margin %
4. Operating Expenses: SGA (sales, general, admin), R&D, depreciation
5. Operating Income (EBIT): gross profit - operating expenses → operating margin %
6. Net Income: EBIT - interest - taxes → net margin %
7. Presentation: monthly columns, YTD, full year plan, prior year comparison

### Cash Flow Projections
1. Operating cash flow: net income + depreciation + working capital changes
2. Investing cash flow: CapEx, acquisitions, asset sales
3. Financing cash flow: debt, equity, dividends
4. Free cash flow (FCF): operating cash flow - CapEx
5. Cash runway: current cash / monthly burn rate = months of runway
6. 13-week cash flow: rolling weekly forecast — standard for treasury management

### Budget Variance Analysis
1. Favorable variance: actual < budget (for costs) or actual > budget (for revenue)
2. Unfavorable variance: opposite of favorable
3. Variance %: (actual - budget) / budget × 100
4. Root cause categories: volume, price/rate, mix, timing, one-time items
5. Materiality threshold: typically 5-10% or $X amount — investigate above threshold
6. Narrative: every material variance needs explanation + corrective action
7. Reforecast: update remaining months based on YTD actuals and known changes

### Scenario Modeling
1. Base case: most likely outcome — use historical trends + known changes
2. Best case: optimistic assumptions — higher revenue, lower costs, faster execution
3. Worst case: pessimistic assumptions — revenue miss, cost overruns, delays
4. Probability weighting: assign probability to each scenario → expected value
5. Sensitivity analysis: vary one input at a time → identify key drivers
6. Monte Carlo: simulate thousands of scenarios with random inputs → probability distribution
7. Breakeven analysis: at what volume/price does the project become profitable?

### Financial Metrics
1. Margins: gross margin, operating margin, net margin — track trends
2. Unit economics: revenue per unit, cost per unit, contribution margin
3. Efficiency ratios: revenue per employee, cost per transaction
4. Growth rates: MoM, QoQ, YoY — compound annual growth rate (CAGR)
5. Working capital: current assets - current liabilities — liquidity indicator

### Model Best Practices
1. Assumptions page: all inputs in one place, clearly labeled, easy to change
2. Color coding: blue = input, black = formula, green = link to other sheet
3. One row per line item, one column per period — no merged cells
4. Error checks: balance sheet balances, cash flow reconciles, no circular references
5. Version control: date-stamped versions, change log, locked approved versions

## Przykłady

### Monthly P&L template
```
## P&L — [Organization] — FY2025

| Line Item              | Jan    | Feb    | Mar    | Q1 Total | Plan   | Var %  |
|------------------------|--------|--------|--------|----------|--------|--------|
| **Revenue**            |        |        |        |          |        |        |
| Gross Revenue          | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| Returns/Discounts      | ($XX)  | ($XX)  | ($XX)  | ($XX)    | ($XX)  |        |
| **Net Revenue**        | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| **COGS**               |        |        |        |          |        |        |
| Direct Labor           | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| Materials              | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| **Gross Profit**       | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| Gross Margin %         | XX.X%  | XX.X%  | XX.X%  | XX.X%    | XX.X%  |        |
| **Operating Expenses** |        |        |        |          |        |        |
| Salaries & Benefits    | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| Facilities             | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| Technology             | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| **Operating Income**   | $XXX   | $XXX   | $XXX   | $XXX     | $XXX   | X.X%   |
| Operating Margin %     | XX.X%  | XX.X%  | XX.X%  | XX.X%    | XX.X%  |        |
```

### Budget variance analysis
```python
def analyze_variance(actual, budget, label="Item"):
    """Analyze budget variance with materiality check."""
    variance = actual - budget
    variance_pct = (variance / budget * 100) if budget != 0 else 0
    favorable = variance > 0 if "revenue" in label.lower() else variance < 0

    return {
        'line_item': label,
        'actual': actual,
        'budget': budget,
        'variance': variance,
        'variance_pct': round(variance_pct, 1),
        'favorable': favorable,
        'material': abs(variance_pct) > 5,  # 5% materiality threshold
        'needs_narrative': abs(variance_pct) > 5
    }
```

### Scenario model structure
```python
scenarios = {
    'best_case':  {'probability': 0.20, 'revenue_growth': 0.15, 'cost_increase': 0.02},
    'base_case':  {'probability': 0.60, 'revenue_growth': 0.08, 'cost_increase': 0.05},
    'worst_case': {'probability': 0.20, 'revenue_growth': 0.02, 'cost_increase': 0.10},
}

def expected_value(scenarios, base_revenue):
    """Calculate probability-weighted expected revenue."""
    ev = sum(
        s['probability'] * base_revenue * (1 + s['revenue_growth'])
        for s in scenarios.values()
    )
    return round(ev, 2)
```

## Anty-wzorce

1. **Hardcoded numbers in formulas**: magic numbers buried in cells — fix: all inputs on assumptions page
2. **Single scenario planning**: only base case without upside/downside — fix: always model 3 scenarios minimum
3. **Ignoring seasonality**: flat monthly distribution of annual budget — fix: use historical monthly patterns
4. **Variance without narrative**: "we missed by 8%" without explanation — fix: every material variance needs root cause
5. **Circular references**: revenue depends on costs which depend on revenue — fix: break circularity with iterative solver or restructure
6. **Over-precision**: forecasting to the dollar for next year — fix: round appropriately, use ranges
7. **Stale assumptions**: using last year's growth rate without validation — fix: review and update assumptions quarterly
8. **Missing sensitivity analysis**: not knowing which inputs matter most — fix: tornado chart of key drivers
