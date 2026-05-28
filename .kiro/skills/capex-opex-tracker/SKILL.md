---
name: "CapEx/OpEx Tracker"
version: "1.0.0"
description: "Capital expenditure tracking, operational cost analysis, depreciation schedules, and budget allocation"
tags:
  - capex
  - opex
  - capital-expenditure
  - operational-costs
  - depreciation
  - budget-allocation
  - asset-management
---

# CapEx/OpEx Tracker

## Kiedy używać
Aktywuj ten skill gdy:
- Śledzisz wydatki kapitałowe (CapEx) i operacyjne (OpEx)
- Klasyfikujesz wydatki jako CapEx vs OpEx
- Budujesz depreciation schedules dla assets
- Alokujesz budżet między CapEx i OpEx
- Przygotowujesz CapEx request lub justification
- Analizujesz total cost of ownership (TCO)

## Instrukcje

### CapEx vs OpEx Classification
1. CapEx (Capital Expenditure): assets with useful life >1 year, capitalized on balance sheet
   - Equipment, machinery, vehicles
   - Building improvements, leasehold improvements
   - Software licenses (perpetual), custom development
   - Infrastructure: servers, network equipment
2. OpEx (Operational Expenditure): day-to-day costs, expensed in current period
   - Salaries, benefits, contractors
   - Rent, utilities, maintenance
   - SaaS subscriptions (monthly/annual)
   - Consumables, supplies, travel
3. Gray areas: cloud infrastructure (usually OpEx), major repairs (CapEx if extends life), R&D (capitalize if meets criteria)

### CapEx Tracking
1. Request process: business case → approval (threshold-based) → PO → receipt → capitalization
2. Approval thresholds: <$10K (manager), <$50K (director), <$250K (VP), >$250K (CFO/board)
3. Asset register: asset ID, description, cost, purchase date, useful life, location, owner
4. In-progress tracking: CIP (Construction in Progress) until asset is placed in service
5. Budget tracking: approved CapEx budget vs committed vs spent vs remaining

### Depreciation Schedules
1. Straight-line: (Cost - Salvage Value) / Useful Life — most common
2. Declining balance: higher depreciation early — accelerated method
3. Units of production: based on usage — good for equipment with variable use
4. Useful life guidelines:
   - IT equipment: 3-5 years
   - Furniture/fixtures: 5-7 years
   - Vehicles: 5 years
   - Buildings: 20-40 years
   - Software: 3-5 years
5. Salvage value: estimated residual value at end of useful life — often 0 for IT
6. Impairment: if asset value drops below book value — write down immediately

### OpEx Analysis
1. Fixed vs variable: fixed (rent, salaries) vs variable (utilities, materials, overtime)
2. Cost per unit: total OpEx / units produced — track trend over time
3. Run rate: annualize current monthly spend — useful for forecasting
4. Cost categories: labor, facilities, technology, travel, professional services
5. Variance analysis: actual vs budget by category — investigate >5% variances

### Budget Allocation
1. Top-down: leadership sets total budget → allocate to departments/projects
2. Bottom-up: departments submit requests → aggregate → negotiate → approve
3. Zero-based: justify every dollar from scratch — no automatic carry-forward
4. CapEx/OpEx ratio: track proportion — shifting to cloud increases OpEx, reduces CapEx
5. Reserve/contingency: 5-10% of total budget for unplanned needs

### TCO (Total Cost of Ownership)
1. Acquisition costs: purchase price, installation, training, migration
2. Operating costs: maintenance, support, licensing, energy, staffing
3. End-of-life costs: decommission, data migration, disposal
4. Hidden costs: downtime, productivity loss during transition, opportunity cost
5. Comparison: TCO over 3-5 years for buy vs lease vs cloud decisions

## Przykłady

### CapEx tracking dashboard
```
## CapEx Dashboard — FY2025 — [Organization]

### Budget Summary
| Category          | Approved | Committed | Spent    | Remaining | % Used |
|-------------------|----------|-----------|----------|-----------|--------|
| IT Equipment      | $500K    | $350K     | $280K    | $150K     | 56%    |
| Facility Upgrades | $300K    | $200K     | $180K    | $100K     | 60%    |
| Software          | $200K    | $150K     | $120K    | $50K      | 60%    |
| **Total CapEx**   | **$1M**  | **$700K** | **$580K**| **$300K** | **58%**|

### Active Projects
| Project           | Budget  | Spent   | Status      | Expected Completion |
|-------------------|---------|---------|-------------|---------------------|
| Server Refresh    | $200K   | $180K   | 90% done    | Q2 2025             |
| Conveyor Upgrade  | $150K   | $50K    | In progress | Q3 2025             |
```

### Depreciation schedule calculation
```python
def straight_line_depreciation(cost, salvage_value, useful_life_years):
    """Calculate straight-line depreciation schedule."""
    annual_depreciation = (cost - salvage_value) / useful_life_years
    schedule = []
    book_value = cost
    for year in range(1, useful_life_years + 1):
        book_value -= annual_depreciation
        schedule.append({
            'year': year,
            'depreciation': round(annual_depreciation, 2),
            'accumulated': round(annual_depreciation * year, 2),
            'book_value': round(max(book_value, salvage_value), 2)
        })
    return schedule

# Example: $120K server, $0 salvage, 5-year life
schedule = straight_line_depreciation(120000, 0, 5)
# Year 1: $24K depreciation, $96K book value
# Year 5: $24K depreciation, $0 book value
```

### OpEx run rate analysis
```python
def calculate_run_rate(monthly_actuals):
    """Calculate annualized run rate from monthly actuals."""
    avg_monthly = sum(monthly_actuals) / len(monthly_actuals)
    return {
        'monthly_average': round(avg_monthly, 2),
        'annual_run_rate': round(avg_monthly * 12, 2),
        'trend': 'increasing' if monthly_actuals[-1] > monthly_actuals[0] else 'decreasing',
        'months_analyzed': len(monthly_actuals)
    }
```

## Anty-wzorce

1. **Misclassifying CapEx as OpEx**: expensing capital items to avoid approval process — fix: follow classification rules, audit regularly
2. **Ignoring TCO**: comparing only purchase price without ongoing costs — fix: always calculate 3-5 year TCO
3. **CapEx hoarding**: requesting budget "just in case" — fix: use-it-or-lose-it with proper justification
4. **No depreciation tracking**: buying assets without tracking their value decline — fix: maintain asset register with depreciation schedules
5. **Budget silos**: CapEx and OpEx managed independently — fix: unified view, understand trade-offs (buy vs lease vs cloud)
6. **Year-end spending rush**: spending remaining budget in Q4 to avoid cuts — fix: rolling budgets, carry-forward policies
7. **Missing salvage value**: assuming all assets depreciate to zero — fix: estimate realistic residual values
8. **No approval trail**: CapEx purchases without documented approval — fix: enforce threshold-based approval workflow
