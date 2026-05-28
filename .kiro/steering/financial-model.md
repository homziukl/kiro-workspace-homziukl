---
inclusion: manual
description: "Financial modeling workflow — P&L, cash flow, budget variance, scenario analysis, business cases"
---

# #financial-model — Financial Modeling Workflow

## Activation
User types `#financial-model` to start a guided financial modeling session.

## Step 1: Model Type Selection
Ask the user which model they need:
1. **P&L Model** — revenue, costs, margins, operating income
2. **Cash Flow Projection** — operating, investing, financing cash flows
3. **Budget Variance Analysis** — plan vs actual with root cause
4. **Business Case / CBA** — investment justification with NPV/IRR/ROI
5. **Scenario Model** — best/base/worst case with sensitivity analysis

## Step 2: Context Gathering
For each model type, gather:
- **P&L**: organization, time period, revenue streams, cost categories
- **Cash Flow**: starting cash, major inflows/outflows, CapEx plans
- **Variance**: budget data, actual data, materiality threshold
- **Business Case**: investment amount, expected benefits, timeline, discount rate
- **Scenario**: base assumptions, key variables to stress-test

## Step 3: Assumptions Documentation
Guide through assumptions:
1. List all input assumptions explicitly
2. Source each assumption (historical data, management estimate, industry benchmark)
3. Flag high-uncertainty assumptions for sensitivity analysis
4. Document what's included and excluded from the model

## Step 4: Model Construction
Build the model step by step:
1. Set up structure (time periods, line items, sections)
2. Input assumptions and historical data
3. Build formulas linking assumptions to outputs
4. Add error checks (balance checks, sign checks, reasonableness)
5. Create summary view with key metrics

## Step 5: Analysis
Run analysis appropriate to model type:
- **P&L**: margin analysis, trend analysis, YoY comparison
- **Cash Flow**: runway calculation, FCF analysis
- **Variance**: materiality check, root cause categorization, corrective actions
- **Business Case**: NPV, IRR, payback period, breakeven analysis
- **Scenario**: tornado chart, probability-weighted expected value

## Step 6: Sensitivity Analysis
For all model types:
1. Identify top 3-5 key drivers
2. Vary each ±10-20% and observe impact on key output
3. Generate tornado diagram ranking inputs by impact
4. Identify breakeven points for critical assumptions

## Step 7: Output
Deliver:
- Executive summary with recommendation and key numbers
- Detailed model with assumptions clearly separated
- Sensitivity analysis results
- Risk factors and limitations
- Appendix with supporting calculations
